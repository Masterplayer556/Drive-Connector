import { lazy, Suspense, useEffect, useMemo, useRef, useState } from "react";
import Icon from "../components/Icon";
import Ring from "../components/Ring";
import { LineSkeleton } from "../components/Skeleton";
import Thumb from "../components/Thumb";
import Topbar from "../components/Topbar";
import { useUI } from "../components/ui";
import Windowed from "../components/Windowed";
import { invalidateAll } from "../lib/cache";
import {
  fetchDuplicates,
  fetchItemsByMd5,
  fetchLookIgnores,
  ignoreDuplicate,
  ignoreLook,
  syncAccounts,
  unignoreDuplicate,
  writeLog,
} from "../lib/db";
import { formatBytes } from "../lib/format";
import { trashItem } from "../lib/google";
import { lookCount, lookGroups, lookMissingCount, scanLook, syncLook, type ScanProgress } from "../lib/lookScan";
import { applyPixel, pairKey, pixelTodo, verified, type PairCheck, type PairStatus } from "../lib/lookVerify";
import { checkPair } from "../lib/pixelRun";
import { DRIVE_PARALLEL, mapPool } from "../lib/pool";
import { navigate } from "../lib/route";
import { accountColor } from "../lib/theme";
import { dupKey as key, inRandom, lookKey, mergeSameId, pickOne, qualityFirst, suggestRemoval } from "../lib/duplicates";
import type { Account, Item } from "../lib/types";
import { AUTO_ROOT } from "./AutoUploadSheet";
import { useKeepAwake } from "../lib/wakelock";

const Viewer = lazy(() => import("../components/Viewer"));
const PixelSheet = lazy(() => import("../components/PixelSheet"));

/** Stand der Bildpunkt-Prüfung je Foto (Vergleichsbild = das beste, bleibt vorausgewählt) */
const CHECK_LABEL: Record<PairStatus, string> = {
  ref: "Bestes · ",
  same: "✓ gleich · ",
  unsure: "? nicht sicher · ",
  pending: "… wird geprüft · ",
};

/** So viele Gruppen kommen pro „Weitere anzeigen“ dazu (gezeichnet werden ohnehin nur die nahe am Bildschirm) */
const PAGE = 30;
/** So viele noch nicht geprüfte Fotos werden beim Öffnen von selbst geprüft (mehr nur auf Knopfdruck) */
const AUTO_SCAN = 400;
/** Gemerkte Urteile der Bildpunkt-Prüfung (Paar von Prüfsummen → Urteil) */
const PIXEL_CACHE = "drivepool.look.pixel.v2";
/**
 * Erste Fassung (Farbe so streng wie Helligkeit): „gleich“, „verschieden“ und mit dem Auge Entschiedenes
 * gelten weiter, „nicht sicher“ wird mit der neuen Rechnung nochmals geprüft.
 */
const PIXEL_CACHE_V1 = "drivepool.look.pixel.v1";
/** Früherer Feinvergleich (nur Screenshots): „verschieden“ gilt weiter */
const FINE_CACHE = "drivepool.look.fine";

function readPixelCache(): Map<string, PairCheck> {
  const out = new Map<string, PairCheck>();
  try {
    const old = JSON.parse(localStorage.getItem(FINE_CACHE) ?? "{}") as Record<string, boolean>;
    for (const [k, same] of Object.entries(old)) if (same === false) out.set(k, { v: "different" });
  } catch {
    /* ignorieren */
  }
  try {
    const v1 = JSON.parse(localStorage.getItem(PIXEL_CACHE_V1) ?? "{}") as Record<string, PairCheck>;
    for (const [k, c] of Object.entries(v1)) if (c && typeof c.v === "string" && (c.eye || c.v !== "unsure")) out.set(k, c);
  } catch {
    /* ignorieren */
  }
  try {
    const saved = JSON.parse(localStorage.getItem(PIXEL_CACHE) ?? "{}") as Record<string, PairCheck>;
    for (const [k, c] of Object.entries(saved)) if (c && typeof c.v === "string") out.set(k, c);
  } catch {
    /* ignorieren */
  }
  return out;
}
function writePixelCache(m: Map<string, PairCheck>) {
  try {
    // Nur die neuesten behalten (Map behält die Reihenfolge des Eintragens); mit dem Auge entschiedene immer
    const all = [...m];
    const keep = [...all.filter(([, c]) => c.eye), ...all.filter(([, c]) => !c.eye).slice(-8000)];
    localStorage.setItem(PIXEL_CACHE, JSON.stringify(Object.fromEntries(keep)));
    localStorage.removeItem(PIXEL_CACHE_V1); // übernommen
  } catch {
    /* ignorieren */
  }
}

/** Eine Gruppe gleicher Fotos: exakt dieselbe Datei (Prüfsumme) oder nur gleich aussehend (andere Datei). */
interface Group {
  /** Prüfsumme bzw. „look:…“ */
  id: string;
  items: Item[];
  total: number;
  ignored: boolean;
  /** Sieht gleich aus, ist aber nicht dieselbe Datei */
  look: boolean;
  /** Bildpunkt-Prüfung je Prüfsumme (nur „sieht gleich aus“): nur „ref“/„same“ darf vorausgewählt werden */
  status?: Record<string, PairStatus>;
}

/** Standard: das Foto in einem selbst sortierten Ordner behalten (nicht in der automatischen Ablage). */
export function defaultKeep(items: Item[]): string {
  const manual = items.filter((i) => !(i.path ?? "").startsWith(`${AUTO_ROOT}/`));
  const pool = manual.length ? manual : items;
  return key([...pool].sort((a, b) => (a.path ?? "").length - (b.path ?? "").length)[0]);
}

/** Pfad mit Umbruchstellen nach jedem „/“ – lange Pfade laufen so über mehrere Zeilen statt abgeschnitten zu werden. */
const breakable = (path: string) =>
  path.split("/").map((part, i, all) => (
    <span key={i}>
      {part}
      {i < all.length - 1 && (
        <>
          /<wbr />
        </>
      )}
    </span>
  ));

/** Bei nur gleich aussehenden Fotos bleibt im Ordner das beste (höchste Auflösung, Originalformat …). */
const preferOf = (g: Pick<Group, "look">) => (g.look ? qualityFirst : undefined);
const suggest = (g: Group) => suggestRemoval(g.items, preferOf(g));
const sizeOf = (g: Group) => Math.max(0, ...g.items.map((i) => i.size ?? 0));
const sameList = (a: string[], b: string[]) => a.length === b.length && a.every((x, i) => x === b[i]);
const folderKeys = (items: Item[]) => items.map((i) => i.parent_key ?? "").sort();

/** Geschätzte Höhe einer Karte (px, mit Abständen), bevor sie das erste Mal gezeichnet wurde */
function cardEstimate(g: Group): number {
  const inner = Math.min(window.innerWidth || 390, 920) - 72;
  const n = Math.max(1, g.items.length);
  const cell = Math.max(110, (inner - 8 * (n - 1)) / n);
  return Math.round(cell + 124 + (g.total >= 3 ? 26 : 0));
}

/** Vorauswahl pro Gruppe: der Vorschlag – sonst alle bis auf eine Kopie. */
function defaults(groups: Group[]): Record<string, string[]> {
  return Object.fromEntries(
    groups.map((g) => {
      const s = suggest(g);
      const k = g.look ? key([...g.items].sort(qualityFirst)[0]) : defaultKeep(g.items);
      const rm = s.size ? [...s] : g.items.map(key).filter((i) => i !== k);
      if (!g.look) return [g.id, rm];
      // Gleich aussehend: nur, was Bildpunkt für Bildpunkt gleich ist – und davon bleibt mindestens eines
      const ok = g.items.filter((i) => verified(g.status?.[i.md5!]));
      const sure = rm.filter((k2) => ok.some((i) => key(i) === k2));
      const kept = ok.filter((i) => !sure.includes(key(i)));
      if (!kept.length && ok.length) return [g.id, sure.filter((k2) => k2 !== key([...ok].sort(qualityFirst)[0]))];
      return [g.id, sure];
    }),
  );
}

export default function DuplikateView({ accounts }: { accounts: Account[] }) {
  const ui = useUI();
  const [exact, setExact] = useState<Group[] | null>(null);
  const [looks, setLooks] = useState<Group[]>([]);
  const all = useMemo(() => (exact ? [...exact, ...looks] : null), [exact, looks]);
  // Fokus: Kopien im selben Ordner und Random-Kopien – der Rest (verschiedene Ordner) eingeklappt
  const suggested = useMemo(() => new Map((all ?? []).map((g) => [g.id, suggest(g)])), [all]);
  const open = useMemo(() => all?.filter((g) => !g.ignored) ?? null, [all]);
  const groups = useMemo(() => open?.filter((g) => !g.look && suggested.get(g.id)?.size) ?? null, [open, suggested]);
  const lookFocus = useMemo(() => open?.filter((g) => g.look && suggested.get(g.id)?.size) ?? [], [open, suggested]);
  const others = useMemo(() => open?.filter((g) => !suggested.get(g.id)?.size) ?? [], [open, suggested]);
  const [showOthers, setShowOthers] = useState(false);
  const [shownOthers, setShownOthers] = useState(PAGE);
  const ignored = useMemo(() => all?.filter((g) => g.ignored) ?? [], [all]);
  const [showIgnored, setShowIgnored] = useState(false);
  const [shownIgnored, setShownIgnored] = useState(PAGE);
  /** Pro Gruppe: diese Kopien kommen weg (der Rest bleibt) */
  const [remove, setRemove] = useState<Record<string, string[]>>({});
  const [shown, setShown] = useState(PAGE);
  const [shownLook, setShownLook] = useState(PAGE);
  const [progress, setProgress] = useState<{ done: number; total: number } | null>(null);
  const [error, setError] = useState<string | null>(null);
  /** Fotos gross ansehen und vergleichen */
  const [viewing, setViewing] = useState<{ items: Item[]; index: number } | null>(null);
  // „Sieht gleich aus“: Stand auf diesem Gerät und laufende Prüfung
  /** count = auf diesem Gerät bekannte Abbilder, missing = Fotos im Pool ohne Abbild (null = noch unbekannt) */
  const [lookInfo, setLookInfo] = useState<{ count: number; missing: number | null }>({ count: 0, missing: null });
  const [scan, setScan] = useState<ScanProgress | null>(null);
  /** Bildpunkt-Prüfung läuft: so viele Paare fertig / insgesamt */
  const [checking, setChecking] = useState<{ done: number; total: number } | null>(null);
  /** Paar mit dem Auge vergleichen (nicht sicher) */
  const [comparing, setComparing] = useState<Group | null>(null);
  const abort = useRef<AbortController | null>(null);
  /** Ansicht noch offen? Nach dem Verlassen startet nichts Neues mehr (Prüfen, Feinvergleich) */
  const alive = useRef(false);
  /** Bricht beim Verlassen die Feinprüfung ab (lädt sonst grosse Vorschauen im Hintergrund weiter) */
  const life = useRef<AbortController | null>(null);
  /** Läuft gerade ein Löschen? (Doppeltippen würde dieselben Fotos zweimal in den Papierkorb schicken) */
  const busy = useRef(false);
  useKeepAwake(!!progress || (!!scan && scan.total > 200)); // Bildschirm bleibt an, solange es läuft

  const load = () =>
    fetchDuplicates()
      .then((list) => {
        if (!alive.current) return;
        const g = mergeSameId(
          list.map((x): Group => {
            const items = Array.isArray(x.items) ? x.items : [];
            return { id: x.md5, items, total: items.length, ignored: !!x.ignored, look: false };
          }),
        );
        setExact(g);
        setRemove((r) => ({ ...r, ...defaults(g) }));
        setError(null);
      })
      .catch((e) => alive.current && setError(e instanceof Error ? e.message : String(e)));

  // Immer nur ein Lauf gleichzeitig: wird währenddessen nochmals geladen (Prüfen fertig, Löschen …), folgt
  // ein zweiter Lauf danach. Zwei gleichzeitige Läufe luden die grossen Vorschauen doppelt und konnten sich
  // gegenseitig mit veraltetem Stand überschreiben.
  const looksRun = useRef<Promise<void> | null>(null);
  const looksAgain = useRef(false);
  const loadLooks = (): Promise<void> => {
    if (looksRun.current) {
      looksAgain.current = true;
      return looksRun.current;
    }
    const run = (async () => {
      try {
        do {
          looksAgain.current = false;
          await loadLooksOnce();
        } while (looksAgain.current && alive.current);
      } finally {
        looksRun.current = null;
      }
    })();
    looksRun.current = run;
    return run;
  };

  // Bildpunkt-Prüfung: Gruppen aus den Abbildern (roh), gemerkte Urteile, Urteile nur für diese Sitzung
  const rawLooks = useRef<Item[][]>([]);
  const lookIgnores = useRef<Map<string, string[]>>(new Map());
  const pixelCache = useRef<Map<string, PairCheck> | null>(null);
  /** Liess sich nicht laden → in dieser Sitzung „nicht sicher“ (beim nächsten Öffnen nochmals) */
  const failed = useRef(new Map<string, PairCheck>());
  /** Stand je Gruppe, für den die Vorauswahl gesetzt wurde – sonst würde jedes Neuzeichnen Angetipptes zurücksetzen */
  const applied = useRef(new Map<string, string>());
  const cacheNow = () => {
    pixelCache.current ??= readPixelCache();
    return failed.current.size ? new Map([...pixelCache.current, ...failed.current]) : pixelCache.current;
  };

  /** Gruppen mit dem aktuellen Stand der Prüfung zeigen */
  const renderLooks = () => {
    if (!alive.current) return;
    const ignores = lookIgnores.current;
    const g = applyPixel(rawLooks.current, cacheNow())
      .map((c): Group => {
        const id = lookKey(c.items.map((i) => i.md5!));
        const ig = ignores.get(id);
        return {
          id,
          items: c.items,
          total: c.items.length,
          look: true,
          status: c.status,
          ignored: !!ig && sameList([...ig].sort(), folderKeys(c.items)),
        };
      })
      .sort((a, b) => sizeOf(b) - sizeOf(a));
    setLooks(g);
    const changed = g.filter((x) => applied.current.get(x.id) !== JSON.stringify(x.status));
    for (const x of changed) applied.current.set(x.id, JSON.stringify(x.status));
    if (changed.length) setRemove((r) => ({ ...r, ...defaults(changed) }));
  };

  /** Gruppen gleich aussehender Fotos aus den Abbildern auf diesem Gerät (ohne Netz bis auf die Fundstellen). */
  const loadLooksOnce = async () => {
    if (!alive.current) return;
    const sets = await lookGroups();
    const count = await lookCount();
    if (!alive.current) return;
    setLookInfo((i) => ({ ...i, count }));
    if (!sets.length) {
      rawLooks.current = [];
      return setLooks([]);
    }
    const [items, ignores] = await Promise.all([fetchItemsByMd5(sets.flat()), fetchLookIgnores()]);
    if (!alive.current) return;
    const byMd5 = new Map<string, Item[]>();
    for (const it of items) if (it.md5) byMd5.set(it.md5, [...(byMd5.get(it.md5) ?? []), it]);
    // Nur noch eine Datei übrig (Rest gelöscht) → keine Gruppe mehr; byte-gleiche Kopien zeigt die Liste oben
    const raw = sets
      .map((set) => set.flatMap((m) => byMd5.get(m) ?? []).sort((a, b) => (a.path ?? "").localeCompare(b.path ?? "")))
      .filter((its) => new Set(its.map((i) => i.md5)).size >= 2);
    // Zuerst prüfen, was oben vorgeschlagen wird (Kopien im selben Ordner)
    rawLooks.current = [
      ...raw.filter((its) => suggestRemoval(its, qualityFirst).size),
      ...raw.filter((its) => !suggestRemoval(its, qualityFirst).size),
    ];
    lookIgnores.current = ignores;
    renderLooks();
    void verifyLooks();
  };

  /**
   * Bildpunkt-Prüfung im Hintergrund: ein Paar nach dem anderen, Ergebnis sofort sichtbar. Nimmt bei jedem
   * Schritt den neuesten Stand der Gruppen (nach Löschen, Neuladen …); beim Verlassen wird abgebrochen.
   */
  const verifying = useRef(false);
  const verifyLooks = async () => {
    if (verifying.current || !alive.current) return;
    verifying.current = true;
    const signal = life.current?.signal;
    let done = 0;
    let shown = Date.now();
    try {
      for (;;) {
        if (!alive.current || signal?.aborted) break;
        const todo = pixelTodo(rawLooks.current, cacheNow());
        if (!todo.length) break;
        setChecking({ done, total: done + todo.length });
        const { key: k, ref, other } = todo[0];
        try {
          const r = await checkPair(ref, other, signal);
          pixelCache.current!.set(k, r.verdict === "unsure" ? { v: r.verdict, p: r.spots } : { v: r.verdict });
        } catch {
          if (signal?.aborted) break;
          failed.current.set(k, { v: "unsure" });
        }
        done++;
        if (Date.now() - shown > 1200) {
          shown = Date.now();
          writePixelCache(pixelCache.current!);
          renderLooks();
        }
      }
    } finally {
      verifying.current = false;
      if (pixelCache.current) writePixelCache(pixelCache.current);
      if (alive.current) {
        setChecking(null);
        renderLooks();
      }
    }
  };

  /** Mit dem Auge entschieden (Vergleichsansicht): gleich → darf weg, verschieden → raus aus der Gruppe */
  const decide = (refMd5: string, otherMd5: string, same: boolean) => {
    const k = pairKey(refMd5, otherMd5);
    cacheNow();
    const prev = pixelCache.current!.get(k) ?? failed.current.get(k);
    pixelCache.current!.set(k, { v: same ? "same" : "different", p: prev?.p, eye: true });
    failed.current.delete(k);
    writePixelCache(pixelCache.current!);
    renderLooks();
  };

  /** Fotos prüfen, die noch kein Abbild haben (egal wie alt – der Server weiss, welche fehlen). */
  const runScan = async () => {
    if (!alive.current) return;
    abort.current?.abort();
    const ac = new AbortController();
    abort.current = ac;
    setScan({ done: 0, total: 0 });
    try {
      await scanLook({ signal: ac.signal, onProgress: (p) => !ac.signal.aborted && setScan(p) });
      await loadLooks();
    } catch (e) {
      if (!ac.signal.aborted) ui.toast(e instanceof Error ? e.message : String(e), "error");
    } finally {
      if (abort.current === ac) {
        abort.current = null;
        setScan(null);
        if (alive.current) {
          const missing = await lookMissingCount().catch(() => null);
          const count = await lookCount();
          if (alive.current) setLookInfo({ count, missing });
        }
      }
    }
  };
  const stopScan = () => {
    abort.current?.abort();
    abort.current = null;
    setScan(null);
    void loadLooks().catch(() => undefined);
    void lookMissingCount()
      .then((missing) => setLookInfo((i) => ({ ...i, missing })))
      .catch(() => undefined);
  };

  useEffect(() => {
    alive.current = true;
    const ac = new AbortController();
    life.current = ac;
    const stillOpen = () => !ac.signal.aborted;
    void load();
    // Sofort zeigen, was auf dem Gerät schon bekannt ist – dann vom Server nachholen (andere Geräte) und
    // fehlende Fotos prüfen: wenige von selbst, viele erst auf Knopfdruck
    void (async () => {
      await loadLooks().catch(() => undefined);
      if (!stillOpen()) return;
      const before = await lookCount();
      await syncLook().catch(() => undefined);
      if (!stillOpen()) return;
      if ((await lookCount()) !== before) await loadLooks().catch(() => undefined);
      const missing = await lookMissingCount().catch(() => null);
      const count = await lookCount();
      // Schon wieder weg? Dann keine Prüfung mehr im Hintergrund starten
      if (!stillOpen()) return;
      setLookInfo({ count, missing });
      if (missing && missing <= AUTO_SCAN && !abort.current) await runScan();
    })().catch(() => undefined);
    return () => {
      alive.current = false;
      ac.abort();
      abort.current?.abort();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const removing = (g: Group) => g.items.filter((i) => (remove[g.id] ?? []).includes(key(i)));
  const wasted = useMemo(
    () => (groups ?? []).reduce((s, g) => s + (g.items[0]?.size ?? 0) * (remove[g.id]?.length ?? 0), 0),
    [groups, remove],
  );
  /** Antippen: Kopie behalten ↔ entfernen (mindestens eine bleibt immer) */
  const toggle = (g: Group, k: string) =>
    setRemove((r) => {
      const cur = r[g.id] ?? [];
      if (cur.includes(k)) return { ...r, [g.id]: cur.filter((x) => x !== k) };
      if (cur.length >= g.items.length - 1) return r;
      return { ...r, [g.id]: [...cur, k] };
    });

  const removeItems = async (items: Item[]) => {
    if (busy.current || !items.length) return;
    busy.current = true;
    // Jede Datei nur einmal (dieselbe Kopie kann in zwei Listen stehen)
    const unique = [...new Map(items.map((i) => [key(i), i])).values()];
    setProgress({ done: 0, total: unique.length });
    let ok = 0;
    try {
      const touched = new Set<string>();
      await mapPool(unique, DRIVE_PARALLEL, async (it) => {
        try {
          await trashItem(it.account_id, it.drive_id);
          touched.add(it.account_id);
          ok++;
        } catch {
          /* weiter */
        }
        setProgress((p) => (p ? { ...p, done: p.done + 1 } : p));
      });
      await writeLog("delete", `Duplikate aufgeräumt: ${ok} Foto(s) in den Papierkorb`, {
        namen: unique.slice(0, 200).map((i) => i.path),
      }).catch(() => undefined);
      await syncAccounts([...touched]).catch(() => undefined);
      invalidateAll();
    } finally {
      busy.current = false;
      setProgress(null);
    }
    ui.toast(
      ok === unique.length
        ? `${ok} Duplikat${ok === 1 ? "" : "e"} entfernt`
        : `${ok} von ${unique.length} entfernt – der Rest liess sich nicht löschen`,
      ok === unique.length ? "ok" : "error",
    );
    await load();
    await loadLooks().catch(() => undefined);
  };

  const cleanGroup = async (g: Group) => {
    const items = removing(g);
    if (items.length) await removeItems(items);
  };

  const cleanAll = async () => {
    if (!groups) return;
    const items = groups.flatMap(removing);
    if (!items.length) return;
    const ok = await ui.confirm({
      title: `${items.length} Duplikate entfernen?`,
      message: `Pro Gruppe bleiben die markierten Fotos erhalten. Die anderen landen im Papierkorb (${formatBytes(wasted)}).`,
      confirmLabel: "Aufräumen",
      danger: true,
    });
    if (ok) await removeItems(items);
  };

  /** „Sieht gleich aus“: alle markierten Fotos aller Gruppen auf einmal löschen (das beste bleibt jeweils) */
  const lookRemoving = lookFocus.flatMap(removing);
  const lookWasted = lookRemoving.reduce((s, i) => s + (i.size ?? 0), 0);
  const cleanAllLooks = async () => {
    if (!lookRemoving.length) return;
    const n = lookRemoving.length;
    const ok = await ui.confirm({
      title: `${n} gleich aussehende${n === 1 ? "s Foto" : " Fotos"} löschen?`,
      message: `Pro Gruppe bleiben die markierten Fotos erhalten (vorausgewählt das beste). Die anderen landen im Papierkorb (${formatBytes(lookWasted)}).`,
      confirmLabel: "Alle löschen",
      danger: true,
    });
    if (ok) await removeItems(lookRemoving);
  };

  const accIndex = (id: string) => accounts.findIndex((a) => a.id === id);

  const mark = (id: string, value: boolean) => {
    const set = (list: Group[]) => list.map((x) => (x.id === id ? { ...x, ignored: value } : x));
    setExact((a) => (a ? set(a) : a));
    setLooks(set);
  };
  /** Gehört thematisch in mehrere Ordner (oder ist doch nicht dasselbe Bild) → alle behalten und nicht mehr vorschlagen */
  const keepAll = async (g: Group) => {
    mark(g.id, true);
    try {
      await (g.look ? ignoreLook(g.id, folderKeys(g.items)) : ignoreDuplicate(g.id));
      ui.toast("Behalten – wird nicht mehr als Duplikat vorgeschlagen", "ok");
    } catch (e) {
      mark(g.id, false);
      ui.toast(e instanceof Error ? e.message : String(e), "error");
    }
  };
  const undoKeepAll = async (g: Group) => {
    mark(g.id, false);
    try {
      await unignoreDuplicate(g.id);
    } catch (e) {
      ui.toast(e instanceof Error ? e.message : String(e), "error");
      await load();
      await loadLooks().catch(() => undefined);
    }
  };
  const folderOf = (it: Item) => (it.path ?? "").split("/").slice(0, -1).join("/") || "Drive";
  const distinctFolders = (g: Group) => new Set(g.items.map((i) => i.parent_key)).size > 1;

  /** Foto gross ansehen – nur, wenn es noch zur Gruppe gehört (die Liste kann sich inzwischen geändert haben) */
  const openViewer = (g: Group, it: Item) => {
    const index = g.items.findIndex((x) => key(x) === key(it));
    if (index >= 0) setViewing({ items: g.items, index });
  };

  const groupCard = (g: Group, gi: number) => {
    const rm = remove[g.id] ?? [];
    const st = g.status;
    const count = (v: PairStatus) => (st ? Object.values(st).filter((x) => x === v).length : 0);
    const unsure = count("unsure");
    const pending = count("pending");
    // „Nur 1 entfernen“ wählt selbst aus – bei gleich aussehenden nur, wenn alle geprüft gleich sind
    const one = g.total >= 3 && rm.length !== 1 && (!g.look || (!unsure && !pending));
    // Nur Karten nahe am Bildschirm werden gezeichnet (Windowed) – sonst ein leerer Platzhalter
    return (
      <Windowed key={g.id} estimate={cardEstimate(g)} style={{ ["--i" as string]: gi }}>
        <section className="card glass dup-group">
          <div className="row between small">
            <span className="muted">
              {g.total}×{g.look ? " · sieht gleich aus" : ` · ${formatBytes(g.items[0]?.size)}`}
              {g.items.some(inRandom) && " · Random"}
            </span>
            <span className="row" style={{ gap: 6, flexWrap: "nowrap" }}>
              {(g.look || distinctFolders(g)) && (
                <button
                  className="btn small ghost"
                  onClick={() => keepAll(g)}
                  title={g.look ? "Nicht dasselbe Bild oder bewusst doppelt" : "Gehört thematisch in mehrere Ordner"}
                >
                  <Icon name="check" size={15} /> {g.total === 2 ? "Beide behalten" : "Alle behalten"}
                </button>
              )}
              <button className="btn small" disabled={!rm.length} onClick={() => cleanGroup(g)}>
                <Icon name="trash" size={15} /> {rm.length} entfernen
              </button>
            </span>
          </div>
          {g.look && !g.ignored && !unsure && (
            <span className={`small dup-verdict ${pending ? "pending" : "same"}`}>
              {pending ? "Wird Pixel für Pixel geprüft …" : "✓ Pixel für Pixel gleich"}
            </span>
          )}
          {g.look && !g.ignored && unsure > 0 && (
            <button className="link small dup-one" onClick={() => setComparing(g)}>
              {unsure === 1 ? "1 Foto" : `${unsure} Fotos`} nicht sicher gleich – Unterschied ansehen
            </button>
          )}
          {one && (
            <button className="link small dup-one" onClick={() => setRemove((r) => ({ ...r, [g.id]: [pickOne(g.items, preferOf(g))] }))}>
              Nur 1 entfernen, {g.total - 1} behalten
            </button>
          )}
          <div className="dup-row">
            {g.items.map((it) => {
              const on = !rm.includes(key(it));
              const ai = accIndex(it.account_id);
              return (
                <div key={key(it)} className="dup-cell">
                  <button className={`dup-item ${on ? "keep" : ""}`} onClick={() => toggle(g, key(it))}>
                    <Thumb item={it} />
                    <span className={`dup-keep ${on ? "" : "gone"}`}>{on ? "Behalten" : "Entfernen"}</span>
                    <span className="dup-path">
                      <span className="dot" style={{ background: accountColor(ai), color: accountColor(ai) }} />
                      <span className="dup-path-text">
                        <span className="dup-folder">{breakable(folderOf(it))}</span>
                        <span className="dup-file">
                          {g.look && st?.[it.md5!] && <span className={`dup-check ${st[it.md5!]}`}>{CHECK_LABEL[st[it.md5!]]}</span>}
                          {g.look && `${it.width && it.height ? `${it.width}×${it.height} · ` : ""}${formatBytes(it.size)} · `}
                          {it.name}
                        </span>
                      </span>
                    </span>
                  </button>
                  <button className="dup-zoom" onClick={() => openViewer(g, it)} aria-label="Gross ansehen und vergleichen">
                    <Icon name="eye" size={15} />
                  </button>
                </div>
              );
            })}
          </div>
        </section>
      </Windowed>
    );
  };

  // Gleiches Bild als andere Datei (neu gespeichert, andere Auflösung …) – ohne KI, über kleine Abbilder auf dem Gerät
  const scanned = lookInfo.count.toLocaleString("de-CH");
  const missing = (lookInfo.missing ?? 0).toLocaleString("de-CH");
  const LookSection = () => (
    <>
      <div className="section-title">
        <span>
          <Icon name="eye" size={14} /> Sieht gleich aus
        </span>
        {lookFocus.length > 0 && <span>{lookFocus.length}</span>}
      </div>
      {scan ? (
        <div className="card glass stack look-scan" style={{ gap: 10 }}>
          <div className="row between small">
            <span>
              {scan.total ? `Fotos werden geprüft … ${scan.done.toLocaleString("de-CH")} von ${scan.total.toLocaleString("de-CH")}` : "Neue Fotos werden gesucht …"}
            </span>
            <button className="link small" onClick={stopScan}>
              Anhalten
            </button>
          </div>
          <div className="look-bar">
            <i style={{ width: `${scan.total ? (scan.done / scan.total) * 100 : 0}%` }} />
          </div>
          <span className="faint small">Du kannst anhalten und später weitermachen – das Geprüfte bleibt (auch für deine anderen Geräte).</span>
        </div>
      ) : lookInfo.missing ? (
        <div className="stack pad" style={{ gap: 8 }}>
          <p className="muted small" style={{ margin: 0 }}>
            Findet dasselbe Bild auch als andere Datei – z. B. zweimal gespeichert, anders benannt oder in anderer Auflösung. Dafür wird
            von jedem Foto einmal eine kleine Vorschau geladen und verglichen (ohne KI, gilt danach für alle Geräte).{" "}
            {missing} Foto{lookInfo.missing === 1 ? "" : "s"} noch nicht geprüft{lookInfo.count > 0 && `, ${scanned} schon`}.
          </p>
          <button className="btn block" onClick={runScan}>
            <Icon name="search" size={18} /> {lookInfo.count > 0 ? `Weiter prüfen (${missing})` : "Alle Fotos prüfen"}
          </button>
        </div>
      ) : null}
      {!scan && (
        <>
          <p className="muted small pad">
            {lookFocus.length > 0
              ? "Gleiches Bild, aber andere Datei (z. B. neu gespeichert oder andere Auflösung). Jedes Foto wird mit dem besten Bildpunkt für Bildpunkt verglichen – vorausgewählt wird nur, was dabei gleich ist. Ist ein Foto nicht sicher gleich, zeigt „Unterschied ansehen“ die Stellen, an denen es sich unterscheidet. "
              : lookInfo.count > 0
                ? "Keine gleich aussehenden Fotos im selben Ordner. "
                : ""}
            {lookInfo.count > 0 && `${scanned} Fotos geprüft.`}
            {checking && ` Pixel für Pixel geprüft: ${checking.done.toLocaleString("de-CH")} von ${checking.total.toLocaleString("de-CH")} …`}
          </p>
          {lookFocus.length > 0 && (
            <div className="stack pad" style={{ marginTop: 10 }}>
              <button className="btn danger block" disabled={!lookRemoving.length} onClick={cleanAllLooks}>
                <Icon name="trash" size={18} /> Alle löschen ({lookRemoving.length} · {formatBytes(lookWasted)})
              </button>
            </div>
          )}
          <div className="stagger">{lookFocus.slice(0, shownLook).map((g, gi) => groupCard(g, gi))}</div>
          {shownLook < lookFocus.length && (
            <div className="stack pad">
              <button className="btn block" onClick={() => setShownLook((n) => n + PAGE)}>
                Weitere anzeigen ({lookFocus.length - shownLook})
              </button>
            </div>
          )}
        </>
      )}
    </>
  );

  // Gleiche Fotos in verschiedenen Ordnern: nicht im Fokus, nur auf Wunsch
  const OthersList = () =>
    others.length === 0 ? null : (
      <>
        <div className="section-title">
          <span>In verschiedenen Ordnern</span>
          <button className="link small" onClick={() => setShowOthers((v) => !v)}>
            {showOthers ? "Ausblenden" : `Anzeigen (${others.length})`}
          </button>
        </div>
        {showOthers && <div className="stagger">{others.slice(0, shownOthers).map((g, gi) => groupCard(g, gi))}</div>}
        {showOthers && shownOthers < others.length && (
          <div className="stack pad">
            <button className="btn block" onClick={() => setShownOthers((n) => n + PAGE)}>
              Weitere anzeigen ({others.length - shownOthers})
            </button>
          </div>
        )}
      </>
    );

  // Bewusst behaltene Gruppen: eingeklappt, mit „Wieder vorschlagen“
  const IgnoredList = () =>
    ignored.length === 0 ? null : (
      <>
        <div className="section-title">
          <span>Bewusst behalten</span>
          <button className="link small" onClick={() => setShowIgnored((v) => !v)}>
            {showIgnored ? "Ausblenden" : `Anzeigen (${ignored.length})`}
          </button>
        </div>
        {showIgnored &&
          ignored.slice(0, shownIgnored).map((g) => (
            <Windowed key={g.id} estimate={124 + 18 * g.items.length}>
              <section className="card glass stack dup-group" style={{ gap: 8 }}>
                <div className="row between small">
                  <span className="muted">
                    {g.total}×{g.look ? " · sieht gleich aus" : ` · ${formatBytes(g.items[0]?.size)}`}
                  </span>
                  <button className="btn small ghost" onClick={() => undoKeepAll(g)}>
                    <Icon name="rotateCcw" size={15} /> Wieder vorschlagen
                  </button>
                </div>
                <div className="row" style={{ gap: 10, alignItems: "center" }}>
                  <div style={{ width: 52, height: 52, borderRadius: 10, overflow: "hidden", flexShrink: 0 }}>
                    <Thumb item={g.items[0]} />
                  </div>
                  <div className="stack" style={{ gap: 2, minWidth: 0 }}>
                    {g.items.map((it) => (
                      <span key={key(it)} className="small dup-folder">
                        {breakable(folderOf(it))}
                      </span>
                    ))}
                  </div>
                </div>
              </section>
            </Windowed>
          ))}
        {showIgnored && shownIgnored < ignored.length && (
          <div className="stack pad">
            <button className="btn block" onClick={() => setShownIgnored((n) => n + PAGE)}>
              Weitere anzeigen ({ignored.length - shownIgnored})
            </button>
          </div>
        )}
      </>
    );

  return (
    <div className="view page-forward">
      <Topbar
        eyebrow={groups ? `${groups.length + lookFocus.length} Gruppen · ${formatBytes(wasted)} doppelt` : "Wird gesucht …"}
        title="Duplikate"
        left={
          <button className="icon-btn" onClick={() => navigate("mehr")} aria-label="Zurück">
            <Icon name="chevronLeft" />
          </button>
        }
      />
      {error && (
        <div className="banner error">
          <Icon name="alert" size={18} />
          {error}
        </div>
      )}

      {progress ? (
        <div className="stack pad">
          <Ring value={progress.done} total={progress.total} label="entfernt" />
        </div>
      ) : groups === null ? (
        <LineSkeleton count={8} />
      ) : (
        <>
          {groups.length === 0 ? (
            lookFocus.length === 0 && (
              <div className="empty">
                <div className="empty-icon">
                  <Icon name="checkCircle" size={34} />
                </div>
                <strong>Keine Duplikate im selben Ordner</strong>
                <span>
                  {others.length
                    ? "Übrig sind nur Fotos, die in verschiedenen Ordnern liegen."
                    : ignored.length
                      ? "Übrig sind nur bewusst behaltene Fotos."
                      : "Jedes Foto ist nur einmal im Pool."}
                </span>
              </div>
            )
          ) : (
            <>
              <p className="muted small pad">
                Hier sind gleiche Fotos im selben Ordner und Kopien direkt im Ordner „Random“ (nicht in Unterordnern), die es schon woanders
                gibt. Antippen = behalten oder entfernen, das Auge zeigt das Foto gross. Bei 3 oder mehr Kopien kannst du auch nur eine
                entfernen.
              </p>
              <div className="stack pad" style={{ marginTop: 10 }}>
                <button className="btn primary block" onClick={cleanAll}>
                  <Icon name="sparkles" size={19} /> Alle aufräumen ({formatBytes(wasted)})
                </button>
              </div>
              <div className="stagger">{groups.slice(0, shown).map((g, gi) => groupCard(g, gi))}</div>
              {shown < groups.length && (
                <div className="stack pad">
                  <button className="btn block" onClick={() => setShown((n) => n + PAGE)}>
                    Weitere anzeigen ({groups.length - shown})
                  </button>
                </div>
              )}
            </>
          )}
          {LookSection()}
          {OthersList()}
          {IgnoredList()}
        </>
      )}
      {comparing && (
        <Suspense fallback={null}>
          <PixelSheet
            group={comparing}
            status={comparing.status ?? {}}
            spots={(a, b) => cacheNow().get(pairKey(a, b))?.p ?? []}
            onDecide={decide}
            onView={(it) => openViewer(comparing, it)}
            onClose={() => setComparing(null)}
          />
        </Suspense>
      )}
      {viewing && viewing.items[viewing.index] && (
        <Suspense fallback={null}>
          <Viewer
            items={viewing.items}
            index={viewing.index}
            accounts={accounts}
            onIndex={(index) => setViewing((v) => (v ? { ...v, index } : v))}
            onClose={() => setViewing(null)}
            // Im grossen Bild gelöscht, verschoben oder umbenannt → Listen danach neu laden
            onChanged={() => {
              if (!alive.current) return;
              void load();
              void loadLooks().catch(() => undefined);
            }}
          />
        </Suspense>
      )}
    </div>
  );
}

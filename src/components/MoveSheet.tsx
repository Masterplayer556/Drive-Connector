import { useEffect, useMemo, useRef, useState } from "react";
import { offerUndo, undoAll, undoFileMoves, undoFolderMove, type MovedFile } from "../lib/undo";
import { invalidateAll, invalidateFolder, loadFolder, patchFolder } from "../lib/cache";
import { fetchFolderParts, syncAccounts, writeLogs, type LogInput } from "../lib/db";
import { moveLogicalFolder, PartialFolderError, PathResolver, pathSegments, SEALED_MESSAGE } from "../lib/folders";
import { crossesSealed } from "../lib/placement";
import { moveWithin } from "../lib/google";
import { planMove } from "../lib/move";
import { childKey, childPath, withOriginalName } from "../lib/naming";
import { DRIVE_PARALLEL, mapPool } from "../lib/pool";
import { hueOf, useFolderColors } from "../lib/folderColors";
import type { Account, Crumb, FolderContent, Item, LogicalFolder } from "../lib/types";
import Icon from "./Icon";
import Ring from "./Ring";
import { useKeepAwake } from "../lib/wakelock";

const ROOT: Crumb = { name: "Drive", path: "", key: "" };

/** Fotos und Ordner verschieben (#10): Zielordner wählen, Konflikte klären, verschieben. */
export default function MoveSheet({
  items,
  folders = [],
  accounts,
  target,
  onClose,
  onUndone,
}: {
  items: Item[];
  /** Ziel schon gewählt (z. B. per Ziehen): Pfad dorthin. Ohne Rückfragen wird dann gleich verschoben. */
  target?: Crumb[];
  /** Ausgewählte Ordner – wandern samt Inhalt, jeder Teil bleibt in seinem Konto */
  folders?: LogicalFolder[];
  accounts: Account[];
  /** moved: neuer Stand der verschobenen Fotos (Name, Ordner, Pfad) – z. B. für die Foto-Ansicht */
  onClose: (changed: boolean, moved?: Map<string, Partial<Item>>) => void;
  /** Nach „Rückgängig“ (auch wenn das Fenster längst zu ist) – z. B. Foto-Ansicht wieder auf den alten Stand */
  onUndone?: () => void;
}) {
  useFolderColors(); // eigene Ordnerfarben (wie im Drive), neu zeichnen sobald geladen
  const [stack, setStack] = useState<Crumb[]>(() => (target?.length ? [ROOT, ...target.filter((c) => c.key)] : [ROOT]));
  const current = stack[stack.length - 1];
  const [content, setContent] = useState<FolderContent | null>(null);
  const [conflictMode, setConflictMode] = useState<"skip" | "rename">("skip");
  const [phase, setPhase] = useState<"pick" | "run" | "done">("pick");
  useKeepAwake(phase === "run"); // Bildschirm bleibt an, solange es läuft
  const [done, setDone] = useState(0);
  const [failed, setFailed] = useState<string[]>([]);
  /** Wie viele Einträge (Ordner und Fotos) tatsächlich verschoben wurden – für den Abschluss-Bildschirm */
  const [okCount, setOkCount] = useState(0);
  const movedTo = useRef(new Map<string, Partial<Item>>());

  useEffect(() => {
    setContent(null);
    loadFolder(current.key)
      .then(setContent)
      .catch(() => setContent({ folders: [], files: [] }));
  }, [current.key]);

  const plan = useMemo(
    () =>
      content && current.key
        ? planMove({
            items,
            targetKey: current.key,
            existingNames: content.files.map((f) => f.name),
            targetBytes: content.files.reduce((s, f) => s + (f.size ?? 0), 0),
            targetHasSubfolders: content.folders.length > 0,
            conflictMode,
            now: new Date(),
          })
        : [],
    [content, current.key, items, conflictMode],
  );
  const count = (s: string) => plan.filter((e) => e.status === s).length;
  const between = plan.filter((e) => e.status === "move" && e.reason === "dazwischen").length;
  // Ordner: nicht in sich selbst, und wenn sie schon hier liegen, bleiben sie
  const parentOf = (k: string) => k.split("/").slice(0, -1).join("/");
  const folderTodo = folders.filter((f) => parentOf(f.key) !== current.key);
  const merging = folderTodo.filter((f) => content?.folders.some((x) => x.key === childKey(current.key, f.name)));
  // Privat und Claude sind abgeschottet: keine Fotos oder Ordner hinein oder heraus
  const sealed =
    !!current.key &&
    (items.some((i) => crossesSealed(i.path ?? "", current.path)) ||
      folders.some((f) => crossesSealed(f.path, childPath(current.path, f.name))));
  const total = count("move") + folderTodo.length;
  const what = [
    items.length ? `${items.length} Foto${items.length === 1 ? "" : "s"}` : "",
    folders.length ? `${folders.length} Ordner` : "",
  ]
    .filter(Boolean)
    .join(" · ");
  const conflictsIfSkip = useMemo(
    () =>
      content && current.key
        ? planMove({
            items,
            targetKey: current.key,
            existingNames: content.files.map((f) => f.name),
            targetBytes: 0,
            targetHasSubfolders: true,
            conflictMode: "skip",
            now: new Date(),
          }).filter((e) => e.status === "conflict").length
        : 0,
    [content, current.key, items],
  );

  // Ziel per Ziehen gewählt: ohne Namenskonflikte, 15-GB-Grenze und Privat-Sperre gleich verschieben
  const autoTried = useRef(false);
  useEffect(() => {
    if (!target || autoTried.current || phase !== "pick" || !content || !current.key) return;
    autoTried.current = true;
    if (!sealed && total > 0 && conflictsIfSkip === 0 && between === 0 && count("limit") === 0 && merging.length === 0) void run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [content, current.key, phase]);

  const run = async () => {
    const todo = plan.filter((e) => e.status === "move");
    setPhase("run");
    const errors: string[] = [];
    const undos: (() => Promise<void>)[] = [];
    const movedFiles: MovedFile[] = [];
    // 1. Ordner (samt Inhalt) – jeder Teil bleibt in seinem Konto
    let okFolders = 0;
    for (const f of folderTodo) {
      try {
        const change = await moveLogicalFolder(f, current, accounts);
        undos.push(undoFolderMove(f, current, change));
        okFolders++;
      } catch (err) {
        if (err instanceof PartialFolderError) undos.push(undoFolderMove(f, current, err.change));
        errors.push(`${f.name}: ${err instanceof Error ? err.message : String(err)}`);
      }
      setDone((d) => d + 1);
    }
    if (folderTodo.length) invalidateAll();
    const offer = () => {
      if (movedFiles.length) undos.push(undoFileMoves(movedFiles));
      if (!undos.length) return;
      const n = movedFiles.length + (undos.length - (movedFiles.length ? 1 : 0));
      offerUndo(`${n} ${n === 1 ? "Eintrag" : "Einträge"} nach „${current.path || "Drive"}“ verschoben`, async () => {
        await undoAll(undos)();
        onUndone?.();
      });
    };
    if (!todo.length) {
      invalidateFolder(current.key);
      setOkCount(okFolders);
      setFailed(errors);
      setPhase("done");
      offer();
      return;
    }
    const logs: LogInput[] = [];
    const gone = new Set<string>();
    try {
      const parts = await fetchFolderParts(current.path);
      const parentBy = new Map(parts.map((p) => [p.account_id, p.drive_id]));
      const resolver = new PathResolver(accounts);
      // Zielordner zuerst – pro Konto einmal und nacheinander (nebeneinander entstünde derselbe Ordner doppelt)
      const noParent = new Map<string, unknown>();
      for (const id of new Set(todo.map((e) => e.item.account_id))) {
        if (parentBy.has(id)) continue;
        try {
          parentBy.set(id, await resolver.ensure(id, pathSegments(current.path)));
        } catch (err) {
          noParent.set(id, err);
        }
      }
      // Dann die Fotos, einige nebeneinander
      await mapPool(todo, DRIVE_PARALLEL, async (e) => {
        try {
          const parent = parentBy.get(e.item.account_id);
          if (!parent) throw noParent.get(e.item.account_id) ?? new Error("Zielordner fehlt");
          if (!e.item.parent_drive_id) throw new Error("Ursprungsordner unbekannt");
          await moveWithin(
            e.item.account_id,
            e.item.drive_id,
            parent,
            e.item.parent_drive_id,
            e.renamed ? { name: e.targetName, description: withOriginalName(e.item.description, e.item.name) } : {},
          );
          gone.add(`${e.item.account_id}|${e.item.drive_id}`);
          movedFiles.push({ item: e.item, to: parent, renamed: e.renamed });
          const name = e.renamed ? e.targetName : e.item.name;
          movedTo.current.set(`${e.item.account_id}|${e.item.drive_id}`, {
            name,
            parent_drive_id: parent,
            parent_key: current.key,
            path: childPath(current.path, name),
          });
          if (e.renamed) {
            logs.push({ kind: "rename", message: `„${e.item.name}“ → „${e.targetName}“ (${e.reason === "dazwischen" ? "stünde zwischen den Nummern" : "Namenskonflikt beim Verschieben"})` });
          }
        } catch (err) {
          errors.push(`${e.item.name}: ${err instanceof Error ? err.message : String(err)}`);
        }
        setDone((d) => d + 1);
      });
      const moved = gone.size;
      logs.unshift({
        kind: "move",
        message: `${moved} Foto${moved === 1 ? "" : "s"} nach „${current.path}“ verschoben`,
        details: { von: [...new Set(todo.map((e) => e.item.path?.replace(/\/[^/]*$/, "")))] },
      });
      await writeLogs(logs);
    } catch (err) {
      // z. B. offline: Zielordner nicht abrufbar – nicht in „Verschieben …“ hängen bleiben
      errors.push(`Verschieben abgebrochen: ${err instanceof Error ? err.message : String(err)}`);
    }
    try {
      // Abgleich: schlägt er fehl, zeigt die App sonst den alten Stand (Foto scheinbar nicht verschoben)
      const ids = [...new Set(todo.map((e) => e.item.account_id))];
      for (let attempt = 0; (gone.size || folderTodo.length) && attempt < 3; attempt++) {
        const res = await syncAccounts(ids).catch(() => null);
        if (res && !res.some((r) => r.error)) break;
        await new Promise((r) => setTimeout(r, 1500 * (attempt + 1)));
      }
      // Verschobene Fotos sofort aus dem alten Ordner nehmen
      for (const k of new Set(items.map((i) => i.parent_key ?? ""))) {
        patchFolder(k, (c) => ({ ...c, files: c.files.filter((f) => !gone.has(`${f.account_id}|${f.drive_id}`)) }));
      }
      invalidateFolder(current.key);
      for (const k of new Set(items.map((i) => i.parent_key ?? ""))) invalidateFolder(k);
    } finally {
      setOkCount(okFolders + movedFiles.length);
      setFailed(errors);
      setPhase("done");
      offer();
    }
  };

  return (
    <>
      <div className="sheet-backdrop" />
      <div className="sheet">
        <div className="sheet-grip" />
        <div className="sheet-head">
          <div style={{ minWidth: 0 }}>
            <div className="muted small ellipsis">
              {what} verschieben nach …
            </div>
            <h2 className="ellipsis">
              {phase === "done" ? (okCount === 0 ? "Nicht verschoben" : "Verschoben") : current.key ? current.name : "Ziel wählen"}
            </h2>
          </div>
          {phase !== "run" && (
            <button className="icon-btn" onClick={() => onClose(phase === "done", movedTo.current)} aria-label="Schliessen">
              <Icon name="x" />
            </button>
          )}
        </div>
        <div className="sheet-body">
          {phase === "pick" && (
            <>
              <div className="crumbs" style={{ paddingTop: 0 }}>
                {stack.map((c, i) => (
                  <button
                    key={c.key + i}
                    className={`crumb ${i === stack.length - 1 ? "current" : ""}`}
                    onClick={() => setStack((s) => s.slice(0, i + 1))}
                  >
                    {i === 0 ? <Icon name="grid" size={13} /> : null}
                    {c.name}
                  </button>
                ))}
              </div>
              {!content ? (
                <div className="spinner" style={{ alignSelf: "center" }} />
              ) : content.folders.filter((f) => !folders.some((x) => x.key === f.key)).length === 0 ? (
                <p className="muted small">Keine Unterordner.</p>
              ) : (
                <div className="folders stagger" style={{ padding: 0 }}>
                  {content.folders.filter((f) => !folders.some((x) => x.key === f.key)).map((f, i) => (
                    <button
                      key={f.key}
                      className="folder"
                      style={{ ["--i" as string]: i, ["--h" as string]: hueOf(f.key, f.name) }}
                      onClick={() =>
                        setStack((s) => [...s, { name: f.name, path: f.path || childPath(current.path, f.name), key: childKey(current.key, f.name) }])
                      }
                    >
                      <span className="folder-icon">
                        <Icon name="folder" size={18} />
                      </span>
                      <span className="folder-name">{f.name}</span>
                    </button>
                  ))}
                </div>
              )}

              {current.key && content && (
                <>
                  {conflictsIfSkip > 0 && (
                    <div className="card glass stack" style={{ margin: 0 }}>
                      <strong>
                        {conflictsIfSkip} Name{conflictsIfSkip === 1 ? "" : "n"} gibt es dort schon
                      </strong>
                      <label className={`choice ${conflictMode === "skip" ? "on" : ""}`}>
                        <input type="radio" checked={conflictMode === "skip"} onChange={() => setConflictMode("skip")} />
                        Überspringen
                      </label>
                      <label className={`choice ${conflictMode === "rename" ? "on" : ""}`}>
                        <input type="radio" checked={conflictMode === "rename"} onChange={() => setConflictMode("rename")} />
                        Mit „Foto_Datum“-Namen verschieben
                      </label>
                    </div>
                  )}
                  {between > 0 && (
                    <p className="faint small" style={{ margin: 0 }}>
                      {between} Foto{between === 1 ? " stünde" : "s stünden"} dort zwischen den Nummern und{" "}
                      {between === 1 ? "bekommt" : "bekommen"} „Foto_“ vorne dran.
                    </p>
                  )}
                  {count("limit") > 0 && (
                    <div className="banner warn" style={{ margin: 0, width: "100%" }}>
                      <Icon name="alert" size={18} />
                      <span>Ziel erreicht 15 GB – {count("limit")} Foto(s) passen nicht mehr hinein.</span>
                    </div>
                  )}
                  {sealed && (
                    <div className="banner warn" style={{ margin: 0, width: "100%" }}>
                      <Icon name="lock" size={18} />
                      <span>{SEALED_MESSAGE}.</span>
                    </div>
                  )}
                  {merging.length > 0 && !sealed && (
                    <p className="faint small" style={{ margin: 0 }}>
                      {merging.map((f) => `„${f.name}“`).join(", ")} gibt es hier schon – die Inhalte werden zusammengeführt.
                    </p>
                  )}
                  <button className="btn primary block" disabled={sealed || total === 0} onClick={run}>
                    <Icon name="move" size={18} /> {total} hierher verschieben
                  </button>
                  {count("same") + folders.length - folderTodo.length > 0 && (
                    <p className="faint small">{count("same") + folders.length - folderTodo.length} liegen schon hier.</p>
                  )}
                </>
              )}
            </>
          )}
          {phase === "run" && <Ring value={done} total={total} label="verschoben" />}
          {phase === "done" && (
            <>
              {okCount > 0 ? (
                <div className="done-check">
                  <svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M20 6 9 17l-5-5" />
                  </svg>
                </div>
              ) : (
                <Icon name="alert" size={48} />
              )}
              <h2 style={{ textAlign: "center" }}>
                {okCount === 0
                  ? "Nichts verschoben"
                  : failed.length
                    ? `${okCount} von ${okCount + failed.length} nach „${current.path}“ verschoben`
                    : `Nach „${current.path}“ verschoben`}
              </h2>
              {failed.length > 0 && (
                <div className="banner error" style={{ margin: 0, width: "100%", display: "block" }}>
                  <ul className="names">
                    {failed.map((f) => (
                      <li key={f}>{f}</li>
                    ))}
                  </ul>
                </div>
              )}
              <button className="btn primary block" onClick={() => onClose(true, movedTo.current)}>
                Fertig
              </button>
            </>
          )}
        </div>
      </div>
    </>
  );
}

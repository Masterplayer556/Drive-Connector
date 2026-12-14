// KI-SUCHE: „Random aufräumen“ – die Fotos direkt in „Random“, gruppiert nach dem Archiv-Ordner, zu dem sie
// am besten passen. Fotos antippen (oder „Alle“), dann „Nach … verschieben“; ein anderer Vorschlag oder ein
// beliebiger Ordner geht auch. Verschoben wird wie überall im selben Konto (MoveSheet).
import { lazy, Suspense, useEffect, useState } from "react";
import Icon from "../components/Icon";
import { GridSkeleton } from "../components/Skeleton";
import Thumb from "../components/Thumb";
import Topbar from "../components/Topbar";
import { invalidateAll } from "../lib/cache";
import { navigate } from "../lib/route";
import type { Account, Crumb, Item } from "../lib/types";
import { staleCatalog } from "./catalog";
import type { CleanupGroup } from "./cleanup";
import { randomCleanup } from "./search";
import { itemKey } from "./store";

const MoveSheet = lazy(() => import("../components/MoveSheet"));

/** „Archiv/Schule/Mathe“ → Brotkrumen für das Verschieben-Fenster */
function crumbsOf(path: string): Crumb[] {
  const parts = path.split("/");
  return parts.map((name, i) => {
    const p = parts.slice(0, i + 1).join("/");
    return { name, path: p, key: p.toLowerCase() };
  });
}

const lastName = (path: string) => path.split("/").pop() ?? path;

export default function RandomCleanupView({ accounts }: { accounts: Account[] }) {
  const [data, setData] = useState<{ groups: CleanupGroup[]; waiting: number } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [move, setMove] = useState<{ items: Item[]; target?: Crumb[] } | null>(null);

  const load = () =>
    randomCleanup()
      .then((d) => (setData(d), setError(null), setSelected(new Set())))
      .catch((e) => (setError(e instanceof Error ? e.message : String(e)), setData((x) => x ?? { groups: [], waiting: 0 })));
  useEffect(() => {
    void load();
  }, []);

  const toggle = (it: Item) =>
    setSelected((s) => {
      const n = new Set(s);
      const k = itemKey(it);
      if (n.has(k)) n.delete(k);
      else n.add(k);
      return n;
    });
  /** Ausgewählte der Gruppe, sonst alle der Gruppe */
  const chosen = (g: CleanupGroup) => {
    const sel = g.items.filter((it) => selected.has(itemKey(it)));
    return sel.length ? sel : g.items;
  };
  const total = data?.groups.reduce((n, g) => n + g.items.length, 0) ?? 0;

  return (
    <div className="view page-forward">
      <Topbar
        eyebrow={data ? `${total} Fotos in Random` : "Lädt …"}
        title="Random aufräumen"
        left={
          <button className="icon-btn" onClick={() => navigate("mehr")} aria-label="Zurück">
            <Icon name="chevronLeft" />
          </button>
        }
      />
      {error && (
        <div className="banner error">
          <Icon name="alert" size={18} />
          <span style={{ flex: 1 }}>{error}</span>
          <button className="btn small" onClick={() => void load()}>
            Nochmals
          </button>
        </div>
      )}
      {data && data.waiting > 0 && (
        <p className="faint small pad">
          {data.waiting} Fotos in Random sind noch nicht gelernt und erscheinen, sobald die KI sie kennt.
        </p>
      )}
      {data === null ? (
        <GridSkeleton />
      ) : total === 0 ? (
        <div className="empty">
          <div className="empty-icon">
            <Icon name="sparkles" size={30} />
          </div>
          <strong>Random ist aufgeräumt</strong>
          <span>Keine gelernten Fotos direkt im Ordner „Random“.</span>
        </div>
      ) : (
        data.groups.map((g) => {
          const pick = chosen(g);
          const some = pick.length < g.items.length;
          return (
            <section key={g.path ?? "none"} className="card glass stack" style={{ margin: "12px 18px" }}>
              <div className="row between">
                <strong className="ellipsis">{g.path ? `→ ${g.path}` : "Kein passender Ordner"}</strong>
                <span className="muted small">{g.items.length}</span>
              </div>
              <div className="grid" style={{ padding: 0 }}>
                {g.items.map((it) => (
                  <button
                    key={itemKey(it)}
                    className={`cell ${selected.has(itemKey(it)) ? "selected" : ""}`}
                    onClick={() => toggle(it)}
                    aria-pressed={selected.has(itemKey(it))}
                    aria-label={it.name}
                  >
                    <Thumb item={it} />
                    <span className={`check ${selected.has(itemKey(it)) ? "on" : ""}`}>
                      {selected.has(itemKey(it)) && <Icon name="check" size={15} />}
                    </span>
                  </button>
                ))}
              </div>
              <div className="row" style={{ flexWrap: "wrap", gap: 6 }}>
                {g.path && (
                  <button className="btn primary small" onClick={() => setMove({ items: pick, target: crumbsOf(g.path!) })}>
                    {some ? `${pick.length} ` : "Alle "}nach „{lastName(g.path)}“
                  </button>
                )}
                {g.alternatives.map((a) => (
                  <button key={a} className="btn small" onClick={() => setMove({ items: pick, target: crumbsOf(a) })}>
                    „{lastName(a)}“
                  </button>
                ))}
                <button className="btn small" onClick={() => setMove({ items: pick })}>
                  Anderer Ordner …
                </button>
              </div>
            </section>
          );
        })
      )}
      {move && (
        <Suspense fallback={null}>
          <MoveSheet
            items={move.items}
            target={move.target}
            accounts={accounts}
            onClose={(changed) => {
              setMove(null);
              if (changed) {
                staleCatalog();
                invalidateAll();
                void load();
              }
            }}
          />
        </Suspense>
      )}
    </div>
  );
}

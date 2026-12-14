// Sammlung „Zuletzt hinzugefügt“: die neusten Fotos und Videos über alle Ordner und Konten – auch solche,
// die nicht über die App kamen (Google-Drive-App, Upload am Schul-PC …) und die man sonst nur findet,
// wenn man den Ordner kennt. Privat und Claude standardmässig ausgeblendet.
import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import Icon from "../components/Icon";
import { GridSkeleton } from "../components/Skeleton";
import { TagDots } from "../components/TagDots";
import Thumb from "../components/Thumb";
import Topbar from "../components/Topbar";
import { fetchRecentItems } from "../lib/db";
import { areaOf } from "../lib/placement";
import { navigate } from "../lib/route";
import { useTags } from "../lib/tags";
import type { Account, Item } from "../lib/types";

const Viewer = lazy(() => import("../components/Viewer"));

const DAY = 86_400_000;

/** Gruppe nach Erstelldatum: Heute, Gestern, Diese Woche, Diesen Monat, Früher. */
export function recentGroup(createdIso: string, now = new Date()): string {
  const start = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  const t = Date.parse(createdIso);
  if (t >= start) return "Heute";
  if (t >= start - DAY) return "Gestern";
  if (t >= start - 6 * DAY) return "Diese Woche";
  if (t >= start - 29 * DAY) return "Letzte 30 Tage";
  return "Früher";
}

/** Liegt in Privat oder Claude (nach Ordner oder Konto)? */
const sealed = (it: Item, roles: Map<string, string>) => {
  const area = areaOf(it.path ?? "");
  const zone = area ?? roles.get(it.account_id) ?? "schule";
  return zone === "privat" || zone === "claude";
};

export default function NeuView({ accounts }: { accounts: Account[] }) {
  useTags();
  const [all, setAll] = useState<Item[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showSealed, setShowSealed] = useState(false);
  const [viewer, setViewer] = useState<number | null>(null);

  const load = () =>
    fetchRecentItems()
      .then((r) => (setAll(r), setError(null)))
      .catch((e) => (setError(e instanceof Error ? e.message : String(e)), setAll((x) => x ?? [])));
  useEffect(() => {
    void load();
  }, []);

  const roles = useMemo(() => new Map(accounts.map((a) => [a.id, a.role as string])), [accounts]);
  const items = useMemo(() => (all ?? []).filter((it) => showSealed || !sealed(it, roles)), [all, showSealed, roles]);
  const hidden = (all?.length ?? 0) - items.length;
  const groups = useMemo(() => {
    const out: { label: string; start: number; list: Item[] }[] = [];
    items.forEach((it, i) => {
      const label = recentGroup(it.created_time!);
      const last = out[out.length - 1];
      if (last?.label === label) last.list.push(it);
      else out.push({ label, start: i, list: [it] });
    });
    return out;
  }, [items]);

  return (
    <div className="view page-forward">
      <Topbar
        eyebrow={all ? `${items.length} Fotos und Videos` : "Lädt …"}
        title="Zuletzt hinzugefügt"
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
      {(hidden > 0 || showSealed) && (
        <div className="pad">
          <button className="link small" onClick={() => setShowSealed((s) => !s)}>
            {showSealed ? "Privat und Claude ausblenden" : `${hidden} aus Privat und Claude zeigen`}
          </button>
        </div>
      )}
      {all === null ? (
        <GridSkeleton />
      ) : items.length === 0 ? (
        <div className="empty">
          <div className="empty-icon">
            <Icon name="image" size={30} />
          </div>
          <strong>Noch nichts</strong>
          <span>Neue Fotos erscheinen hier, egal in welchem Ordner sie landen.</span>
        </div>
      ) : (
        groups.map((g) => (
          <section key={g.label}>
            <div className="section-title">
              <span>{g.label}</span>
              <span>{g.list.length}</span>
            </div>
            <div className="grid">
              {g.list.map((f, j) => (
                <button key={`${f.account_id}|${f.drive_id}`} className="cell" onClick={() => setViewer(g.start + j)}>
                  <Thumb item={f} />
                  <TagDots item={f} />
                  <span className="cell-name">{f.name}</span>
                  {f.mime_type?.startsWith("video/") && (
                    <span className="cell-play">
                      <Icon name="play" size={14} />
                    </span>
                  )}
                </button>
              ))}
            </div>
          </section>
        ))
      )}
      {viewer !== null && items.length > 0 && (
        <Suspense fallback={null}>
          <Viewer items={items} index={viewer} accounts={accounts} onIndex={setViewer} onClose={() => setViewer(null)} onChanged={() => void load()} />
        </Suspense>
      )}
    </div>
  );
}

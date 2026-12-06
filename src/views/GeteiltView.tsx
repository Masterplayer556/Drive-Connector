import { lazy, Suspense, useEffect, useState } from "react";
import Icon from "../components/Icon";
import { FolderSkeleton, GridSkeleton } from "../components/Skeleton";
import Thumb from "../components/Thumb";
import Topbar from "../components/Topbar";
import { listShared } from "../lib/google";
import { folderHue } from "../lib/theme";
import { navigate } from "../lib/route";
import { mergeShared, type SharedEntry } from "../lib/shared";
import type { Account } from "../lib/types";

const Viewer = lazy(() => import("../components/Viewer"));

type Content = { folders: SharedEntry[]; files: SharedEntry[]; failed: string[] };

/** Zuletzt geladener Stand pro Ordner – beim Zurückkehren sofort da, frisch geladen wird trotzdem */
const cache = new Map<string, Content>();

/**
 * Für mich freigegeben: Fotos, Videos und Ordner, die andere Leute für eines der Konten freigegeben haben.
 * Live von Google (nicht im Index, nicht im Pool) und nur zum Ansehen.
 */
export default function GeteiltView({ accounts, params }: { accounts: Account[]; params: URLSearchParams }) {
  const accountId = params.get("a");
  const folderId = params.get("f");
  const folderName = params.get("n");
  const key = `${accountId ?? ""}|${folderId ?? ""}`;
  const [content, setContent] = useState<Content | null>(() => cache.get(key) ?? null);
  const [viewer, setViewer] = useState<number | null>(null);
  const [reload, setReload] = useState(0);

  const active = accounts.filter((a) => a.status === "active");
  const ids = active.map((a) => a.id).join(",");

  useEffect(() => {
    setContent(cache.get(key) ?? null);
    let alive = true;
    // In einem Ordner nur das Konto fragen, über das er freigegeben ist; oben alle Konten
    const asked = folderId ? active.filter((a) => a.id === accountId) : active;
    void Promise.all(
      asked.map((a) =>
        listShared(a.id, folderId)
          .then((files) => ({ accountId: a.id, files, error: null as string | null }))
          .catch(() => ({ accountId: a.id, files: [], error: a.email })),
      ),
    ).then((lists) => {
      if (!alive) return;
      const merged = mergeShared(lists, accounts.map((a) => a.email), folderId);
      const next = { ...merged, failed: lists.flatMap((l) => (l.error ? [l.error] : [])) };
      cache.set(key, next);
      setContent(next);
    });
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, ids, reload]);

  const items = content?.files.map((e) => e.item) ?? [];
  const back = () => (folderId ? history.back() : navigate("mehr"));
  const open = (e: SharedEntry) => navigate("geteilt", { a: e.item.account_id, f: e.item.drive_id, n: e.item.name });
  const emailOf = (id: string) => accounts.find((a) => a.id === id)?.email;

  const count = content ? content.files.length : 0;
  return (
    <div className="view page-forward">
      <Topbar
        eyebrow={content ? `${count} ${count === 1 ? "Datei" : "Dateien"}${content.folders.length ? ` · ${content.folders.length} Ordner` : ""}` : "Lädt …"}
        title={folderName ?? "Mit mir geteilt"}
        left={
          <button className="icon-btn" onClick={back} aria-label="Zurück">
            <Icon name="chevronLeft" />
          </button>
        }
        right={
          <button className="icon-btn" onClick={() => setReload((n) => n + 1)} aria-label="Neu laden">
            <Icon name="refresh" size={19} />
          </button>
        }
      />
      {content && content.failed.length > 0 && (
        <div className="card glass" style={{ marginBottom: 12 }}>
          <span className="status-pill err">Nicht geladen</span>{" "}
          <span className="small">{content.failed.join(", ")} – Konto unter „Konten“ prüfen.</span>
        </div>
      )}
      {content === null ? (
        <>
          {!folderId && <FolderSkeleton count={2} />}
          <GridSkeleton />
        </>
      ) : content.folders.length === 0 && content.files.length === 0 ? (
        <div className="empty">
          <div className="empty-icon">
            <Icon name="share" size={30} />
          </div>
          <strong>{folderId ? "Keine Fotos in diesem Ordner" : "Nichts mit dir geteilt"}</strong>
          <span>
            {folderId
              ? "Hier liegen keine Fotos oder Videos."
              : "Fotos und Ordner, die dir jemand in Google Drive freigibt, erscheinen hier."}
          </span>
        </div>
      ) : (
        <>
          {content.folders.length > 0 && (
            <div className="folders stagger">
              {content.folders.map((e, i) => (
                <button key={`${e.item.account_id}|${e.item.drive_id}`} className="folder" style={{ ["--i" as string]: i, ["--h" as string]: folderHue(e.item.name) }} onClick={() => open(e)}>
                  <span className="folder-icon">
                    <Icon name="folder" size={20} />
                  </span>
                  <span style={{ minWidth: 0 }}>
                    <div className="folder-name">{e.item.name}</div>
                    <div className="folder-meta ellipsis">
                      {[e.from && `von ${e.from}`, accounts.length > 1 && emailOf(e.item.account_id)].filter(Boolean).join(" · ")}
                    </div>
                  </span>
                </button>
              ))}
            </div>
          )}
          {content.files.length > 0 && (
            <div className="grid stagger">
              {content.files.map((e, i) => (
                <button key={`${e.item.account_id}|${e.item.drive_id}`} className="cell" style={{ ["--i" as string]: i }} onClick={() => setViewer(i)}>
                  <Thumb item={e.item} />
                  <span className="cell-name">{e.item.name}</span>
                  {e.item.mime_type?.startsWith("video/") && (
                    <span className="cell-play">
                      <Icon name="play" size={14} />
                    </span>
                  )}
                </button>
              ))}
            </div>
          )}
        </>
      )}
      {viewer !== null && items.length > 0 && (
        <Suspense fallback={null}>
          <Viewer items={items} index={viewer} accounts={accounts} onIndex={setViewer} onClose={() => setViewer(null)} readOnly />
        </Suspense>
      )}
    </div>
  );
}

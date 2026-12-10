// Speicher für „offline verfügbare“ Ordner: eigener Cache (Cache Storage), den das Aufräumen der
// Vorschaubilder (thumbEvict.ts) und der Service Worker (public/sw.js räumt nur „drive-pool-…“) nicht anfasst.
// Bilder liegen unter denselben Adressen wie im Vorschau-Cache („__thumbs/<konto>/<datei>/<grösse>“),
// Ordnerinhalte als JSON unter „__offline/folder/<schlüssel>“.
import type { FolderContent } from "./types";

export const OFFLINE_CACHE = "drivepool-offline-v1";
/** Liste der gesicherten Ordner (siehe offline.ts) */
export const OFFLINE_INDEX_KEY = "drivepool.offline";

/** Schlüssel der offline gesicherten Ordner */
export function savedOfflineKeys(): string[] {
  try {
    return (JSON.parse(localStorage.getItem(OFFLINE_INDEX_KEY) ?? "[]") as { key: string }[]).map((f) => f.key);
  } catch {
    return [];
  }
}

const within = (key: string, parent: string) => key === parent || parent === "" || key.startsWith(`${parent}/`);

/**
 * Was ohne Netz von einem gesicherten Stand gezeigt wird: in einem gesicherten Ordner alles; in einem Ordner
 * darüber (nur als Weg dorthin gesichert) bloss die Unterordner, die zu einem gesicherten Ordner führen –
 * keine anderen Ordner (die liessen sich ohne Netz nicht öffnen) und keine Fotos (deren Bilder fehlen).
 */
export function offlineView<T extends FolderContent>(key: string, content: T, saved: readonly string[]): T {
  if (saved.some((s) => within(key, s))) return content;
  return { ...content, folders: content.folders.filter((f) => saved.some((s) => within(s, f.key))), files: [] };
}

let cachePromise: Promise<Cache | null> | null = null;
export function offlineCache(): Promise<Cache | null> {
  if (!cachePromise) {
    cachePromise = (typeof caches !== "undefined" ? caches.open(OFFLINE_CACHE) : Promise.resolve(null)).catch(() => null);
  }
  return cachePromise;
}

export const snapshotUrl = (key: string) => new URL(`./__offline/folder/${encodeURIComponent(key) || "_root"}`, document.baseURI).toString();
export const listUrl = (key: string) => new URL(`./__offline/list/${encodeURIComponent(key) || "_root"}`, document.baseURI).toString();

/** Gespeicherter Ordnerinhalt (für ohne Netz) – mit dem Datum, an dem er gesichert wurde. */
export async function readSnapshot(key: string): Promise<(FolderContent & { offlineAt: string }) | null> {
  try {
    const res = await (await offlineCache())?.match(snapshotUrl(key));
    return res ? offlineView(key, (await res.json()) as FolderContent & { offlineAt: string }, savedOfflineKeys()) : null;
  } catch {
    return null;
  }
}

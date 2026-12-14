// KI-SUCHE: welche Fotos/Videos es gibt (aus dem bestehenden Index in Postgres – nur lesen)
// und deren Vorschaubilder fürs Modell.
import { GRID_SIZE } from "../lib/thumbs";
import { supabase } from "../lib/supabase";
import { fetchThumbBlobs } from "../lib/thumbSource";
import type { Item } from "../lib/types";
import { itemKey } from "./store";

const COLS = "account_id,drive_id,name,is_folder,mime_type,parent_drive_id,size,md5,taken_at,created_time,description,path,parent_key";
const PAGE = 1000;
const FRESH_MS = 10 * 60_000;

let cached: { at: number; items: Map<string, Item>; complete: boolean } | null = null;
let loading: Promise<Map<string, Item>> | null = null;

/** Alle Fotos und Videos in „Meine Ablage“ aller Konten. */
export function catalog(force = false): Promise<Map<string, Item>> {
  if (!force && cached && Date.now() - cached.at < FRESH_MS) return Promise.resolve(cached.items);
  loading ??= (async () => {
    const out = new Map<string, Item>();
    let expected: number | null = null;
    for (let from = 0; ; from += PAGE) {
      const { data, error, count } = await supabase
        .from("items")
        .select(COLS, from === 0 ? { count: "exact" } : undefined)
        .eq("is_folder", false)
        .not("path", "is", null)
        .or("mime_type.like.image/*,mime_type.like.video/*")
        .order("account_id")
        .order("drive_id")
        .range(from, from + PAGE - 1);
      if (error) throw new Error(error.message);
      if (from === 0) expected = count ?? null;
      for (const it of (data ?? []) as Item[]) out.set(itemKey(it), it);
      if (!data || data.length < PAGE) break;
    }
    // Vollständig = so viele wie die Datenbank zählt (und nicht leer – leer heisst eher „nicht angemeldet“)
    cached = { at: Date.now(), items: out, complete: out.size > 0 && expected !== null && out.size >= expected };
    return out;
  })().finally(() => (loading = null));
  return loading;
}

/** Wurde der zuletzt geladene Katalog vollständig geholt? Nur dann darf man daraus auf gelöschte Fotos schliessen. */
export const catalogComplete = () => cached?.complete ?? false;

/** Nach Änderungen (Löschen, Verschieben, Umbenennen) beim nächsten Mal frisch laden. */
export function staleCatalog() {
  cached = null;
}

// Gleiche Adressen wie src/lib/thumbs.ts → bereits angesehene Fotos kommen direkt aus dem Gerätespeicher
const THUMB_CACHE = "drivepool-thumbs-v1";
const cacheUrl = (it: Item) => new URL(`./__thumbs/${it.account_id}/${it.drive_id}/${GRID_SIZE}`, document.baseURI).toString();

/**
 * Vorschaubilder für mehrere Fotos desselben Ordners (max. 30).
 * Anders als getThumb() bleibt hier nichts im Arbeitsspeicher liegen – wichtig bei tausenden Fotos.
 */
/** Vorschaubilder holen: nach so langer Zeit abbrechen (sonst bleibt das Lernen hängen) und später nochmals. */
const THUMB_TIMEOUT = 45_000;

export async function thumbsFor(items: Item[]): Promise<Map<string, Blob>> {
  const out = new Map<string, Blob>();
  const cache = "caches" in window ? await caches.open(THUMB_CACHE).catch(() => null) : null;
  const missing: Item[] = [];
  for (const it of items) {
    const hit = await cache?.match(cacheUrl(it)).catch(() => undefined);
    if (hit) out.set(itemKey(it), await hit.blob());
    else missing.push(it);
  }
  if (missing.length) {
    const first = missing[0];
    const blobs = await fetchThumbBlobs(first.account_id, first.parent_drive_id ?? null, missing.map((m) => m.drive_id), GRID_SIZE, {
      timeout: THUMB_TIMEOUT,
    });
    for (const it of missing) {
      const blob = blobs.get(it.drive_id);
      if (blob) out.set(itemKey(it), blob);
    }
  }
  return out;
}

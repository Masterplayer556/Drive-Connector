// Bildpunkt-Prüfung ausführen: Bilder laden und vergleichen (Browser).
// Bevorzugt die Originaldateien – Googles Vorschauen sind neu komprimiert, darin gehen feine Unterschiede
// im Rauschen unter. Nur wenn das Original zu gross ist oder sich nicht lesen lässt, die grosse Vorschau.
import { downloadBlob } from "./google";
import { comparePictures, cropSpots, PIXEL_MAX, SAME_K_THUMB, THUMB_MAX, type PixelResult, type Spot } from "./pixelVerify";
import { fetchThumbBlobs } from "./thumbSource";
import type { Item } from "./types";

/** Originale bis zu dieser Grösse laden (Datei / Bildpunkte – mehr belastet den Speicher des iPhones zu stark) */
const ORIGINAL_BYTES = 40e6;
const ORIGINAL_PIXELS = 4096 * 4096;
const READABLE = /^image\/(jpeg|pjpeg|png|webp|gif|bmp|avif|heic|heif)$/i;

export function originalOk(i: Pick<Item, "mime_type" | "size" | "width" | "height">): boolean {
  if (!READABLE.test(i.mime_type ?? "")) return false;
  if (!i.size || i.size > ORIGINAL_BYTES) return false;
  if (i.width && i.height && i.width * i.height > ORIGINAL_PIXELS) return false;
  return true;
}

type Source = "original" | "thumb";

// Das Vergleichsbild kommt in jedem Paar der Gruppe vor → die letzten paar Dateien merken
const recent = new Map<string, Promise<Blob>>();
function remembered(key: string, load: () => Promise<Blob>): Promise<Blob> {
  let p = recent.get(key);
  if (!p) {
    p = load();
    p.catch(() => recent.delete(key));
    recent.set(key, p);
    while (recent.size > 3) recent.delete(recent.keys().next().value!);
  }
  return p;
}

function blobOf(i: Item, source: Source, signal?: AbortSignal): Promise<Blob> {
  const key = `${source}|${i.account_id}|${i.drive_id}`;
  return remembered(key, async () => {
    if (source === "original") return downloadBlob(i.account_id, i.drive_id, signal);
    const m = await fetchThumbBlobs(i.account_id, i.parent_drive_id, [i.drive_id], THUMB_MAX, { timeout: 60_000 });
    const b = m.get(i.drive_id);
    if (!b) throw new Error("Vorschau nicht verfügbar");
    return b;
  });
}

async function pairBlobs(a: Item, b: Item, source: Source, signal?: AbortSignal): Promise<[Blob, Blob]> {
  const ba = await blobOf(a, source, signal);
  const bb = await blobOf(b, source, signal);
  return [ba, bb];
}

const aborted = (e: unknown) => e instanceof DOMException && e.name === "AbortError";

/** Ein Paar vergleichen. Wirft, wenn keines der beiden Verfahren klappt (→ später nochmals). */
export async function checkPair(ref: Item, other: Item, signal?: AbortSignal): Promise<PixelResult & { source: Source }> {
  if (originalOk(ref) && originalOk(other)) {
    try {
      const [a, b] = await pairBlobs(ref, other, "original", signal);
      return { ...(await comparePictures(a, b, PIXEL_MAX, signal)), source: "original" };
    } catch (e) {
      if (aborted(e) || signal?.aborted) throw e;
      // z. B. HEIC, das dieser Browser nicht lesen kann → Vorschau
    }
  }
  const [a, b] = await pairBlobs(ref, other, "thumb", signal);
  return { ...(await comparePictures(a, b, THUMB_MAX, signal, SAME_K_THUMB)), source: "thumb" };
}

/** Ausschnitte um die auffälligen Stellen (Vergleichsansicht) – aus denselben Bildern wie die Prüfung */
export async function pairCrops(ref: Item, other: Item, spots: Spot[]): Promise<[Blob, Blob][]> {
  if (originalOk(ref) && originalOk(other)) {
    try {
      const [a, b] = await pairBlobs(ref, other, "original");
      return await cropSpots(a, b, spots);
    } catch {
      /* Vorschau versuchen */
    }
  }
  const [a, b] = await pairBlobs(ref, other, "thumb");
  return cropSpots(a, b, spots);
}

/** Beide Bilder ganz (klein) – für Unterschiede über das ganze Bild (Helligkeit, verschoben) */
export async function pairPreviews(ref: Item, other: Item): Promise<[Blob, Blob]> {
  return pairBlobs(ref, other, "thumb");
}

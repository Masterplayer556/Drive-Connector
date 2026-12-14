// KI-SUCHE: „Random aufräumen“ – für die Fotos direkt im Ordner „Random“ (nicht in Unterordnern davon)
// Archiv-Ordner vorschlagen, deren Fotos ähnlich aussehen. Reine Funktionen (getestet in cleanup.test.ts).
// Ein Ordner wird durch den Mittelwert der Fingerabdrücke seiner gelernten Fotos beschrieben; ein Foto
// passt zu dem Ordner, dessen Mittelwert ihm am nächsten liegt.
import { inRandom } from "../lib/duplicates";
import { areaOf } from "../lib/placement";
import type { Item } from "../lib/types";
import { prototypeOf } from "./names";
import { dot, normalize } from "./rank";

/** So viele gelernte Fotos braucht ein Ordner mindestens, um vorgeschlagen zu werden */
export const MIN_FOLDER_PHOTOS = 3;
/** Darunter passt kein Ordner gut genug (Bild-zu-Mittelwert-Ähnlichkeit) */
export const MIN_SCORE = 0.6;

export interface Suggestion {
  /** Ordnerpfad, z. B. „Archiv/Mathe“ */
  path: string;
  score: number;
}

const folderOf = (it: Item) => (it.path ?? "").split("/").slice(0, -1).join("/");

/** Fotos direkt in „Random“ im Archiv (bzw. ohne Bereich), die schon gelernt sind. */
export function randomPhotos(items: Map<string, Item>, vectors: Map<string, Float32Array>): [string, Item][] {
  return [...items].filter(([k, it]) => {
    if (!inRandom(it) || !vectors.has(k)) return false;
    const area = areaOf(it.path ?? "");
    return area === null || area === "schule";
  });
}

/** Mittelwert der Fingerabdrücke pro Archiv-Ordner (ohne Random), nur Ordner mit genug gelernten Fotos. */
export function folderPrototypes(items: Map<string, Item>, vectors: Map<string, Float32Array>): Map<string, Float32Array> {
  const keysBy = new Map<string, string[]>();
  for (const [k, it] of items) {
    if (!vectors.has(k) || inRandom(it) || areaOf(it.path ?? "") !== "schule") continue;
    const folder = folderOf(it);
    if (!folder.includes("/")) continue; // direkt in „Archiv“ – kein eigener Ordner
    keysBy.set(folder, [...(keysBy.get(folder) ?? []), k]);
  }
  const out = new Map<string, Float32Array>();
  for (const [folder, keys] of keysBy) {
    if (keys.length < MIN_FOLDER_PHOTOS) continue;
    const proto = prototypeOf(keys, vectors);
    if (proto) out.set(folder, proto);
  }
  return out;
}

/** Die passendsten Ordner für ein Foto (beste zuerst). */
export function suggestFor(v: Float32Array, protos: Map<string, Float32Array>, k = 3): Suggestion[] {
  const q = normalize(v);
  return [...protos]
    .map(([path, p]) => ({ path, score: dot(q, p) }))
    .filter((s) => s.score >= MIN_SCORE)
    .sort((a, b) => b.score - a.score)
    .slice(0, k);
}

export interface CleanupGroup {
  /** Bester Vorschlag für alle Fotos der Gruppe; null = kein Ordner passt gut genug */
  path: string | null;
  items: Item[];
  /** Weitere Vorschläge (die zweit- und drittbesten der Fotos dieser Gruppe), meiste zuerst */
  alternatives: string[];
}

/** Fotos nach ihrem besten Ordner gruppieren (grösste Gruppe zuerst, „kein Vorschlag“ zuletzt). */
export function groupSuggestions(photos: [string, Item][], vectors: Map<string, Float32Array>, protos: Map<string, Float32Array>): CleanupGroup[] {
  const groups = new Map<string | null, { items: Item[]; alt: Map<string, number> }>();
  for (const [k, it] of photos) {
    const s = suggestFor(vectors.get(k)!, protos);
    const best = s[0]?.path ?? null;
    const g = groups.get(best) ?? { items: [] as Item[], alt: new Map<string, number>() };
    g.items.push(it);
    for (const a of s.slice(1)) g.alt.set(a.path, (g.alt.get(a.path) ?? 0) + 1);
    groups.set(best, g);
  }
  return [...groups]
    .map(([path, g]) => ({
      path,
      items: g.items,
      alternatives: [...g.alt].sort((a, b) => b[1] - a[1]).map(([p]) => p).filter((p) => p !== path).slice(0, 3),
    }))
    .sort((a, b) => Number(a.path === null) - Number(b.path === null) || b.items.length - a.items.length);
}

// Bildpunkt-Prüfung für „Sieht gleich aus“-Gruppen (reine Funktionen, getestet).
// Jedes Foto der Gruppe wird mit dem besten (dem, das bleiben würde) verglichen, siehe pixelVerify.ts:
// - gleich      → darf zum Löschen vorausgewählt werden
// - verschieden → raus aus der Gruppe (nicht dasselbe Bild)
// - nicht sicher / noch nicht geprüft → bleibt drin, wird aber nie vorausgewählt
// Urteile werden pro Paar von Prüfsummen gemerkt – jedes Paar wird nur einmal geladen und verglichen.
import { qualityFirst } from "./duplicates";
import type { Spot, Verdict } from "./pixelVerify";
import type { Item } from "./types";

export const pairKey = (a: string, b: string) => (a < b ? `${a}+${b}` : `${b}+${a}`);

/** Gemerktes Urteil zu einem Paar */
export interface PairCheck {
  v: Verdict;
  /** Auffällige Stellen (bei „nicht sicher“) */
  p?: Spot[];
  /** Mit dem Auge entschieden (in der Vergleichsansicht) */
  eye?: boolean;
}

export type PairStatus = "ref" | "same" | "unsure" | "pending";

/** Ein Foto pro Prüfsumme; das erste ist das beste (bleibt, Vergleichsbild). */
export function reps(items: Item[]): Item[] {
  const byMd5 = new Map<string, Item>();
  for (const i of items) if (i.md5 && !byMd5.has(i.md5)) byMd5.set(i.md5, i);
  return [...byMd5.values()].sort(qualityFirst);
}

/**
 * Urteil ohne Bildpunkte: beide mit Aufnahmezeit, aber verschiedener → nicht dasselbe Foto (Serienbild,
 * zweite Aufnahme). Eine Kopie behält die Aufnahmezeit des Originals.
 */
export function quickVerdict(a: Pick<Item, "taken_at">, b: Pick<Item, "taken_at">): Verdict | null {
  if (a.taken_at && b.taken_at && a.taken_at !== b.taken_at) return "different";
  return null;
}

export interface Pair {
  key: string;
  ref: Item;
  other: Item;
}

/** Urteil zu einem Paar – aus der Aufnahmezeit oder gemerkt (undefined = noch nicht geprüft) */
function verdictOf(ref: Item, other: Item, cache: ReadonlyMap<string, PairCheck>): Verdict | undefined {
  return quickVerdict(ref, other) ?? cache.get(pairKey(ref.md5!, other.md5!))?.v;
}

export interface Checked {
  items: Item[];
  /** Prüfsumme → Stand (das Vergleichsbild ist „ref“) */
  status: Record<string, PairStatus>;
}

/**
 * Eine Gruppe aufteilen: alles, was nicht verschieden vom Vergleichsbild ist, bleibt beisammen. Die
 * verschiedenen werden untereinander nochmals verglichen (mit dem besten von ihnen als Vergleichsbild) –
 * sonst ginge z. B. ein Duplikat-Paar verloren, nur weil das beste Foto eine bearbeitete Fassung ist.
 * `todo` sammelt die Paare ohne Urteil.
 */
function split(items: Item[], cache: ReadonlyMap<string, PairCheck>, out: Checked[], todo: Map<string, Pair>) {
  const [ref, ...rest] = reps(items);
  if (!ref || !rest.length) return;
  const status: Record<string, PairStatus> = { [ref.md5!]: "ref" };
  const apart = new Set<string>();
  for (const other of rest) {
    const v = verdictOf(ref, other, cache);
    if (v === "different") apart.add(other.md5!);
    else status[other.md5!] = v === "same" ? "same" : v === "unsure" ? "unsure" : "pending";
    if (v === undefined) {
      const key = pairKey(ref.md5!, other.md5!);
      if (!todo.has(key)) todo.set(key, { key, ref, other });
    }
  }
  if (Object.keys(status).length >= 2) out.push({ items: items.filter((i) => i.md5! in status), status });
  if (apart.size >= 2) split(items.filter((i) => apart.has(i.md5!)), cache, out, todo);
}

/** Paare, die noch Bildpunkt für Bildpunkt verglichen werden müssen (Gruppen in der gegebenen Reihenfolge). */
export function pixelTodo(groups: Item[][], cache: ReadonlyMap<string, PairCheck>): Pair[] {
  const todo = new Map<string, Pair>();
  for (const items of groups) split(items, cache, [], todo);
  return [...todo.values()];
}

/** Gruppen nach der Prüfung – eine Gruppe kann wegfallen (alle verschieden) oder sich aufteilen. */
export function applyPixel(groups: Item[][], cache: ReadonlyMap<string, PairCheck>): Checked[] {
  const out: Checked[] = [];
  for (const items of groups) split(items, cache, out, new Map());
  return out;
}

/** Darf dieses Foto vorausgewählt werden (gleich wie das Vergleichsbild oder es selbst)? */
export const verified = (s: PairStatus | undefined) => s === "ref" || s === "same";

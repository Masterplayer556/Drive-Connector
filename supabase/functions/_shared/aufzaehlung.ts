// Aufzählungs-Schutz (Regel 16): Fotos ohne reine Zahl als Namen dürfen nicht zwischen den
// nummerierten Fotos eines Ordners stehen (z. B. „12_Tafel.png“ zwischen 12.png und 13.png).
// Wer dort landen würde, bekommt „Foto_“ vorne dran und rutscht hinter alle Zahlen.
//
// Bewusst ohne Importe: dieselbe Datei nutzen die App (src/lib/aufzaehlung.ts) und der Nacht-Job (Deno).
// Sortierung genau wie in der Ordneransicht (src/lib/naming.ts → naturalCompare).

const collator = new Intl.Collator("de", { numeric: true, sensitivity: "base" });

export function naturalCompare(a: string, b: string): number {
  return collator.compare(a, b) || (a < b ? -1 : a > b ? 1 : 0);
}

function splitName(name: string): { base: string; ext: string } {
  const i = name.lastIndexOf(".");
  if (i <= 0) return { base: name, ext: "" };
  return { base: name.slice(0, i), ext: name.slice(i) };
}

/**
 * Name ohne Endung nur aus Ziffern („0080.png“, „5.jpg“) – Teil der Aufzählung.
 * Dieselbe Regel steht als Regex in der Datenbank (numbered_folder_files): ^[0-9]{1,15}(\.[^.]*)?$
 */
export function isNumberName(name: string): boolean {
  return /^[0-9]{1,15}$/.test(splitName(name).base);
}

/** Bereich der Aufzählung: erste und letzte reine Zahl in Ordner-Reihenfolge (null = keine). */
export function numberRange(names: Iterable<string>): { lo: string; hi: string } | null {
  let lo: string | null = null;
  let hi: string | null = null;
  for (const n of names) {
    if (!isNumberName(n)) continue;
    if (lo === null || naturalCompare(n, lo) < 0) lo = n;
    if (hi === null || naturalCompare(n, hi) > 0) hi = n;
  }
  return lo !== null && hi !== null ? { lo, hi } : null;
}

/** Steht der Name (keine reine Zahl) zwischen der ersten und der letzten Zahl? */
export function isInTheWay(name: string, range: { lo: string; hi: string } | null): boolean {
  if (!range || isNumberName(name)) return false;
  return naturalCompare(range.lo, name) < 0 && naturalCompare(name, range.hi) < 0;
}

/**
 * Neuer Name hinter allen Zahlen: „Foto_“ vorne dran, bei Gleichstand „_2“, „_3“ …
 * `taken` (Kleinbuchstaben) wird um den neuen Namen ergänzt.
 */
export function outOfTheWayName(name: string, taken: Set<string>): string {
  const { base, ext } = splitName(name);
  let to = `Foto_${base}${ext}`;
  for (let i = 2; taken.has(to.toLowerCase()); i++) to = `Foto_${base}_${i}${ext}`;
  taken.add(to.toLowerCase());
  return to;
}

export interface GuardRename<T> {
  file: T;
  from: string;
  to: string;
}

/**
 * Prüft einen ganzen Ordner (alle Konten-Hälften zusammen): welche Fotos stehen zwischen den Nummern,
 * und wie heissen sie danach? Reihenfolge der Rückgabe = Reihenfolge in der Ordneransicht.
 */
export function guardFolder<T extends { name: string }>(files: T[]): GuardRename<T>[] {
  const range = numberRange(files.map((f) => f.name));
  if (!range) return [];
  const taken = new Set(files.map((f) => f.name.toLowerCase()));
  return files
    .filter((f) => isInTheWay(f.name, range))
    .sort((a, b) => naturalCompare(a.name, b.name))
    .map((f) => ({ file: f, from: f.name, to: outOfTheWayName(f.name, taken) }));
}

/** Beschreibung beim Umbenennen: „Originalname: …“ – ein schon vorhandener (echter) Originalname bleibt. */
export function describeOriginal(description: string | null | undefined, original: string): string {
  const d = (description ?? "").trimEnd();
  if (/^Originalname: /m.test(d)) return d;
  return d ? `${d}\nOriginalname: ${original}` : `Originalname: ${original}`;
}

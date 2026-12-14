// Aufzählungs-Schutz (Regel 16): zur Aufzählung eines Ordners gehören reine Zahlen (1, 2, 3 …) und Zahlen mit
// Buchstaben (1a, 3b, 4e …), jeweils mit beliebiger Endung. Alles andere darf nicht dazwischen stehen
// (z. B. „12_Tafel.png“ oder „1d25cf91….PNG“ zwischen 12.png und 13.png) – egal wie es heisst.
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
 * Teil der Aufzählung: Name ohne Endung ist eine Zahl, optional mit ein oder zwei Buchstaben dahinter –
 * „5.jpg“, „0080.png“, „1a“, „3b.PNG“, „12ab.jpg“. Nicht: „12_Tafel“, „12a1“, „1d25cf91…“, „IMG_0008“.
 * Höchstens 9 Ziffern – längere Namen sind Zeitstempel (z. B. „1701432000000.jpg“), keine Aufzählung.
 * Dieselbe Regel steht als Regex in der Datenbank (numbered_folder_files, pure_number): ^[0-9]{1,9}[a-z]{0,2}(\.[^.]*)?$ (ohne Gross/Klein)
 */
export function isSequenceName(name: string): boolean {
  return /^[0-9]{1,9}[a-z]{0,2}$/i.test(splitName(name).base);
}

/** Endungen von Videos – wie in src/lib/media.ts (VIDEO_EXT) */
const VIDEO_EXT = /\.(mov|mp4|m4v|avi|mkv|webm|3gp|3g2|hevc|mts|m2ts|wmv|flv|mpg|mpeg)$/i;

/**
 * Video? Nach Dateityp, sonst nach Endung. Videos stehen in jedem Ordner immer ganz unten, nach allen Fotos
 * (src/lib/media.ts → videosLast) – sie können eine Aufzählung also weder unterbrechen noch dazu gehören.
 */
export function isVideoFile(f: { name: string; mime_type?: string | null }): boolean {
  if (f.mime_type) return f.mime_type.startsWith("video/");
  return VIDEO_EXT.test(f.name);
}

/** Bereich der Aufzählung: erstes und letztes Glied (Zahl oder Zahl+Buchstabe) in Ordner-Reihenfolge (null = keine). */
export function numberRange(names: Iterable<string>): { lo: string; hi: string } | null {
  let lo: string | null = null;
  let hi: string | null = null;
  for (const n of names) {
    if (!isSequenceName(n)) continue;
    if (lo === null || naturalCompare(n, lo) < 0) lo = n;
    if (hi === null || naturalCompare(n, hi) > 0) hi = n;
  }
  return lo !== null && hi !== null ? { lo, hi } : null;
}

/** Steht der Name (kein Glied der Aufzählung) zwischen dem ersten und dem letzten Glied? */
export function isInTheWay(name: string, range: { lo: string; hi: string } | null): boolean {
  if (!range || isSequenceName(name)) return false;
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
 * und wie heissen sie danach? Videos zählen nicht (stehen immer unten). Reihenfolge der Rückgabe = Reihenfolge in der Ordneransicht.
 */
export function guardFolder<T extends { name: string; mime_type?: string | null }>(files: T[]): GuardRename<T>[] {
  // Nur Fotos: Videos stehen ohnehin unten (siehe isVideoFile)
  const photos = files.filter((f) => !isVideoFile(f));
  const range = numberRange(photos.map((f) => f.name));
  if (!range) return [];
  const taken = new Set(files.map((f) => f.name.toLowerCase()));
  return photos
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

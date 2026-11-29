// Aufzählungs-Schutz (Regel 16) in der App – reine Funktionen (getestet in aufzaehlung.test.ts).
// Die Regel selbst (wer steht zwischen den Nummern, wie heisst er danach) liegt in der gemeinsamen Datei
// mit dem Nacht-Job, damit App und Server genau gleich entscheiden. Prüfen und Umbenennen: aufzaehlungCheck.ts.
import { guardFolder, naturalCompare, type GuardRename } from "../../supabase/functions/_shared/aufzaehlung";
import type { Item } from "./types";

export {
  guardFolder,
  isInTheWay,
  isSequenceName,
  numberRange,
  outOfTheWayName,
  type GuardRename,
} from "../../supabase/functions/_shared/aufzaehlung";

/** Was der Umbenennen-Schritt von einem Foto braucht (Item und GuardRow passen beide). */
export type GuardFile = Pick<Item, "account_id" | "drive_id" | "name" | "description"> & { path: string | null };

export interface GuardFinding<T extends GuardFile = GuardFile> {
  /** Ordner-Schlüssel (Kleinbuchstaben) */
  key: string;
  /** Ordnerpfad zum Anzeigen */
  path: string;
  renames: GuardRename<T>[];
}

const folderOf = (path: string | null) => (path ?? "").replace(/\/[^/]*$/, "");

/** Fotos nach Ordner gruppieren und jeden Ordner prüfen. Ordner ohne Befund fallen weg, sortiert nach Pfad. */
export function findInTheWay<T extends GuardFile & { parent_key: string | null }>(files: T[]): GuardFinding<T>[] {
  const byFolder = new Map<string, T[]>();
  for (const f of files) {
    const k = f.parent_key ?? "";
    const list = byFolder.get(k);
    if (list) list.push(f);
    else byFolder.set(k, [f]);
  }
  const out: GuardFinding<T>[] = [];
  for (const [key, list] of byFolder) {
    const renames = guardFolder(list);
    if (renames.length) out.push({ key, path: folderOf(renames[0].file.path), renames });
  }
  return out.sort((a, b) => naturalCompare(a.path, b.path));
}

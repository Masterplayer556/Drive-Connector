// Upload-Plan: Duplikate, 15-GB-Grenze, Nummerierung, Zahlen-Schutz und Namenskonflikte.
import { isInTheWay, numberRange, outOfTheWayName } from "../../supabase/functions/_shared/aufzaehlung";
import { protectedName, pureNumber, splitExt } from "./naming";

export const FOLDER_LIMIT_BYTES = 15 * 1024 ** 3;

export interface PlanFile {
  id: string;
  name: string;
  size: number;
  md5: string;
}

export type EntryStatus = "upload" | "duplicate" | "conflict" | "limit";
export type RenameReason = "reihenfolge" | "zahlenschutz" | "konflikt" | "dazwischen";

export interface PlanEntry {
  id: string;
  originalName: string;
  targetName: string;
  size: number;
  md5: string;
  status: EntryStatus;
  renamed: RenameReason | null;
  /** Nummer bei Reihenfolge-Upload */
  number: number | null;
}

export interface PlanInput {
  files: PlanFile[];
  /** Reihenfolge-Upload aktiv (Regel 11) */
  orderMode: boolean;
  /** Vom Nutzer angetippte Reihenfolge (IDs); nur diese werden nummeriert, die übrigen behalten ihren Namen */
  order: string[];
  /** Erste Nummer für den Reihenfolge-Upload */
  startNumber: number;
  /** Namen, die im Zielordner bereits existieren (alle Konten) */
  existingNames: string[];
  /** Prüfsummen, die im Pool schon vorkommen */
  knownMd5: Set<string>;
  /** Duplikate aus anderen Ordnern trotzdem hochladen (Foto gehört in mehrere Ordner) */
  allowPoolDuplicates?: boolean;
  /** Prüfsummen, die im Zielordner selbst schon liegen – die werden immer übersprungen */
  folderMd5?: Set<string>;
  /** Alle Duplikate trotzdem hochladen (auch solche im Zielordner und doppelte in der Auswahl) */
  allowDuplicates?: boolean;
  /** Gesamtgrösse der Fotos, die direkt im Zielordner liegen */
  folderBytes: number;
  folderHasSubfolders: boolean;
  /** Bei Namenskonflikt: überspringen oder mit Foto_Datum-Namen hochladen */
  conflictMode: "skip" | "rename";
  now: Date;
  limitBytes?: number;
}

export function orderedFiles(files: PlanFile[], order: string[]): PlanFile[] {
  const byId = new Map(files.map((f) => [f.id, f]));
  const seen = new Set<string>();
  const out: PlanFile[] = [];
  for (const id of order) {
    const f = byId.get(id);
    if (f && !seen.has(id)) {
      out.push(f);
      seen.add(id);
    }
  }
  for (const f of files) if (!seen.has(f.id)) out.push(f);
  return out;
}

export function planUpload(input: PlanInput): PlanEntry[] {
  const limit = input.limitBytes ?? FOLDER_LIMIT_BYTES;
  const files = input.orderMode ? orderedFiles(input.files, input.order) : input.files;

  const entries: PlanEntry[] = files.map((f) => ({
    id: f.id,
    originalName: f.name,
    targetName: f.name,
    size: f.size,
    md5: f.md5,
    status: "upload",
    renamed: null,
    number: null,
  }));

  // 1. Duplikate (im Pool oder doppelt in der Auswahl)
  const seenMd5 = new Set(input.allowPoolDuplicates ? (input.folderMd5 ?? []) : input.knownMd5);
  if (!input.allowDuplicates) {
    for (const e of entries) {
      if (seenMd5.has(e.md5)) e.status = "duplicate";
      else seenMd5.add(e.md5);
    }
  }

  const tapped = new Set(input.orderMode ? input.order : []);

  // 2. Ordner ohne Unterordner: Grenze 15 GB (Regel 4). Fotos, die wegen eines Namenskonflikts gar nicht
  //    hochgeladen werden (Modus „überspringen“, siehe Schritt 3), zählen nicht mit.
  if (!input.folderHasSubfolders) {
    let bytes = input.folderBytes;
    const names = new Set(input.existingNames.map((n) => n.toLowerCase()));
    for (const e of entries) {
      if (e.status !== "upload") continue;
      const keepsName = !tapped.has(e.id) && pureNumber(e.originalName) === null;
      if (keepsName && input.conflictMode !== "rename" && names.has(e.originalName.toLowerCase())) continue;
      if (bytes + e.size >= limit) e.status = "limit";
      else {
        bytes += e.size;
        if (keepsName) names.add(e.originalName.toLowerCase());
      }
    }
  }

  // 3. Namen – im Reihenfolge-Modus bekommen nur angetippte Fotos eine Nummer
  const taken = new Set(input.existingNames.map((n) => n.toLowerCase()));
  let next = input.startNumber;
  for (const e of entries) {
    if (e.status !== "upload") continue;
    if (tapped.has(e.id)) {
      e.number = next;
      e.targetName = `${next}${splitExt(e.originalName).ext}`;
      e.renamed = "reihenfolge";
      next++;
    } else if (pureNumber(e.originalName) !== null) {
      e.targetName = protectedName(e.originalName, input.now, taken);
      e.renamed = "zahlenschutz";
    } else if (taken.has(e.originalName.toLowerCase())) {
      if (input.conflictMode === "rename") {
        e.targetName = protectedName(e.originalName, input.now, taken);
        e.renamed = "konflikt";
      } else {
        e.status = "conflict";
        continue;
      }
    }
    taken.add(e.targetName.toLowerCase());
  }

  // 4. Aufzählungs-Schutz (Regel 16): Fotos ohne reine Zahl, die sonst zwischen den Nummern stünden –
  //    den schon vorhandenen im Zielordner (alle Konten) und den neu vergebenen –, bekommen „Foto_“ vorne dran.
  //    Beispiel: Ordner mit 1.png … 50.png, Upload „12_Tafel.png“ → „Foto_12_Tafel.png“ (hinter allen Zahlen).
  const range = numberRange([
    ...input.existingNames,
    ...entries.filter((e) => e.status === "upload" && e.renamed === "reihenfolge").map((e) => e.targetName),
  ]);
  for (const e of entries) {
    if (e.status !== "upload" || e.renamed === "reihenfolge" || !isInTheWay(e.targetName, range)) continue;
    taken.delete(e.targetName.toLowerCase());
    e.targetName = outOfTheWayName(e.targetName, taken);
    e.renamed = "dazwischen";
  }
  return entries;
}

export function summarize(entries: PlanEntry[]) {
  const count = (s: EntryStatus) => entries.filter((e) => e.status === s).length;
  return {
    upload: count("upload"),
    duplicate: count("duplicate"),
    conflict: count("conflict"),
    limit: count("limit"),
    renamed: entries.filter((e) => e.status === "upload" && e.renamed && e.renamed !== "reihenfolge").length,
    numbered: entries.filter((e) => e.status === "upload" && e.renamed === "reihenfolge").length,
  };
}

/** Konflikte, die es ohne Umbenennen gäbe (für die Rückfrage im Upload-Dialog). */
export function conflictCount(input: PlanInput): number {
  return summarize(planUpload({ ...input, conflictMode: "skip" })).conflict;
}

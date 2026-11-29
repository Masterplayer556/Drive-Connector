// Fotos in einen anderen Ordner verschieben (#10). Ein Foto bleibt immer in seinem Konto –
// fehlt der Zielordner dort, wird der Pfad angelegt (Regel 3, Konzept „Verschieben“).
import { isInTheWay, numberRange, outOfTheWayName } from "../../supabase/functions/_shared/aufzaehlung";
import { protectedName } from "./naming";
import { FOLDER_LIMIT_BYTES } from "./plan";
import type { Item } from "./types";

export type MoveStatus = "move" | "same" | "conflict" | "limit";

export interface MoveEntry {
  item: Item;
  status: MoveStatus;
  targetName: string;
  renamed: boolean;
  /** Warum umbenannt: Name gab es schon, oder das Foto stünde zwischen den Nummern (Regel 16) */
  reason?: "konflikt" | "dazwischen";
}

export function planMove(input: {
  items: Item[];
  /** Pfad des Zielordners (logisch) */
  targetKey: string;
  existingNames: string[];
  targetBytes: number;
  targetHasSubfolders: boolean;
  conflictMode: "skip" | "rename";
  now: Date;
  limitBytes?: number;
}): MoveEntry[] {
  const limit = input.limitBytes ?? FOLDER_LIMIT_BYTES;
  const taken = new Set(input.existingNames.map((n) => n.toLowerCase()));
  let bytes = input.targetBytes;
  const entries: MoveEntry[] = input.items.map((item) => {
    if (item.parent_key === input.targetKey) return { item, status: "same", targetName: item.name, renamed: false };
    let targetName = item.name;
    let renamed = false;
    let reason: MoveEntry["reason"];
    if (taken.has(item.name.toLowerCase())) {
      if (input.conflictMode === "skip") return { item, status: "conflict", targetName, renamed };
      targetName = protectedName(item.name, input.now, taken);
      renamed = true;
      reason = "konflikt";
    }
    const size = item.size ?? 0;
    if (!input.targetHasSubfolders && bytes + size >= limit) return { item, status: "limit", targetName, renamed };
    bytes += size;
    taken.add(targetName.toLowerCase());
    return { item, status: "move", targetName, renamed, reason };
  });

  // Aufzählungs-Schutz (Regel 16): Fotos ohne reine Zahl, die im Ziel zwischen den Nummern stünden
  // (vorhandene und mitverschobene Zahlen-Fotos), bekommen „Foto_“ vorne dran.
  const range = numberRange([...input.existingNames, ...entries.filter((e) => e.status === "move").map((e) => e.targetName)]);
  for (const e of entries) {
    if (e.status !== "move" || !isInTheWay(e.targetName, range)) continue;
    taken.delete(e.targetName.toLowerCase());
    e.targetName = outOfTheWayName(e.targetName, taken);
    e.renamed = true;
    e.reason = "dazwischen";
  }
  return entries;
}

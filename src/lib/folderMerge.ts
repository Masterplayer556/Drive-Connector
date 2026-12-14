// Doppelte Ordner im selben Konto zusammenführen: gleicher Pfad, mehrere Ordner (z. B. vom Rebalancing am 3.11.,
// bevor doppeltes Anlegen verhindert wurde). Der Ordner mit dem meisten Inhalt bleibt; der Inhalt der anderen
// wird in ihn verschoben (im selben Konto, nichts wird kopiert), die leeren Doppel kommen in den Papierkorb.
// Gibt es darin wieder gleichnamige Unterordner, entstehen neue Doppel – die nächste Runde führt sie zusammen.
import { syncAccounts, writeLog } from "./db";
import { moveWithin, queryIds, trashItem } from "./google";
import { DRIVE_PARALLEL, mapPool } from "./pool";
import { supabase } from "./supabase";

export interface DuplicateFolder {
  account_id: string;
  path: string;
  /** Der erste bleibt (meister Inhalt) */
  drive_ids: string[];
}

export async function fetchDuplicateFolders(): Promise<DuplicateFolder[]> {
  const { data, error } = await supabase.rpc("duplicate_folders");
  if (error) throw new Error(error.message);
  return (data ?? []) as DuplicateFolder[];
}

async function childrenOf(accountId: string, folderId: string): Promise<string[]> {
  const ids: string[] = [];
  for (let from = 0; ; from += 1000) {
    const { data, error } = await supabase
      .from("items")
      .select("drive_id")
      .eq("account_id", accountId)
      .eq("parent_drive_id", folderId)
      .order("drive_id")
      .range(from, from + 999);
    if (error) throw new Error(error.message);
    ids.push(...(data ?? []).map((r) => r.drive_id as string));
    if (!data || data.length < 1000) break;
  }
  return ids;
}

/** Tags der weggeräumten Ordner an den bleibenden hängen. */
async function moveFolderTags(accountId: string, from: string, to: string) {
  const { data } = await supabase.from("item_tags").select("owner_id, tag").eq("account_id", accountId).eq("drive_id", from);
  if (!data?.length) return;
  await supabase
    .from("item_tags")
    .upsert(data.map((r) => ({ owner_id: r.owner_id, account_id: accountId, drive_id: to, tag: r.tag })), {
      onConflict: "owner_id,account_id,drive_id,tag",
      ignoreDuplicates: true,
    });
  await supabase.from("item_tags").delete().eq("account_id", accountId).eq("drive_id", from);
}

/**
 * Führt alle doppelten Ordner zusammen (höchstens 5 Runden für verschachtelte Doppel).
 * Ein Doppel kommt nur in den Papierkorb, wenn er bei Google wirklich leer ist.
 */
export async function mergeDuplicateFolders(onProgress: (text: string) => void): Promise<{ merged: number; moved: number; failed: string[] }> {
  let merged = 0;
  let moved = 0;
  const failed: string[] = [];
  for (let round = 1; round <= 5; round++) {
    const groups = await fetchDuplicateFolders();
    if (!groups.length) break;
    const touched = new Set<string>();
    for (const g of groups) {
      const [keep, ...others] = g.drive_ids;
      for (const other of others) {
        onProgress(`„${g.path}“ zusammenführen …`);
        const kids = await childrenOf(g.account_id, other);
        let ok = true;
        await mapPool(kids, DRIVE_PARALLEL, async (id) => {
          try {
            await moveWithin(g.account_id, id, keep, other);
            moved++;
          } catch (e) {
            ok = false;
            failed.push(`${g.path}: ${e instanceof Error ? e.message : String(e)}`);
          }
        });
        // Nur weg, wenn bei Google nichts mehr drin ist (der Index kann hinterherhinken)
        const left = ok ? await queryIds(g.account_id, `'${other}' in parents and trashed = false`, 1).catch(() => ["?"]) : ["?"];
        if (!left.length) {
          await moveFolderTags(g.account_id, other, keep).catch(() => undefined);
          await trashItem(g.account_id, other).then(
            () => void merged++,
            (e) => failed.push(`${g.path}: ${e instanceof Error ? e.message : String(e)}`),
          );
        }
        touched.add(g.account_id);
      }
    }
    await syncAccounts([...touched]).catch(() => undefined);
    if (failed.length) break;
  }
  if (merged || moved) {
    await writeLog("move", `Doppelte Ordner zusammengeführt: ${merged} Ordner weggeräumt, ${moved} Einträge verschoben`, {
      ...(failed.length ? { fehler: failed.slice(0, 50) } : {}),
    }).catch(() => undefined);
  }
  return { merged, moved, failed };
}

// Dateien ohne Ordner: Google kennt bei ihnen keinen Elternordner (z. B. lagen sie in einem fremden Ordner,
// der gelöscht oder nicht mehr geteilt wurde). Sie haben darum keinen Pfad und erscheinen nirgends in der
// App – nicht im Drive, nicht in Suche, Duplikaten oder Statistik –, belegen aber Speicher im Konto.
// „In Ordner holen“ hängt sie in einen echten Ordner „<Bereich>/Ohne Ordner“; danach sind sie normal sichtbar.
import { AREA_FOLDER } from "./areas";
import { syncAccounts, writeLog } from "./db";
import { PathResolver } from "./folders";
import { addParent } from "./google";
import { DRIVE_PARALLEL, mapPool } from "./pool";
import { supabase } from "./supabase";
import type { Account } from "./types";

export const ORPHAN_FOLDER = "Ohne Ordner";

export interface Orphan {
  account_id: string;
  drive_id: string;
  name: string;
  size: number | null;
}

/** Dateien ohne Elternordner, pro Konto. */
export async function fetchOrphans(): Promise<Map<string, Orphan[]>> {
  const out = new Map<string, Orphan[]>();
  for (let from = 0; ; from += 1000) {
    const { data, error } = await supabase
      .from("items")
      .select("account_id, drive_id, name, size")
      .is("parent_drive_id", null)
      .eq("is_folder", false)
      .order("account_id")
      .order("drive_id")
      .range(from, from + 999);
    if (error) throw new Error(error.message);
    for (const o of (data ?? []) as Orphan[]) out.set(o.account_id, [...(out.get(o.account_id) ?? []), o]);
    if (!data || data.length < 1000) break;
  }
  return out;
}

/** Ordnerpfad für die Dateien eines Kontos, z. B. „Archiv/Ohne Ordner“. */
export const orphanPath = (account: Pick<Account, "role">) => `${AREA_FOLDER[account.role] ?? AREA_FOLDER.schule}/${ORPHAN_FOLDER}`;

/** Dateien ohne Ordner in „<Bereich>/Ohne Ordner“ desselben Kontos holen (es wird nichts kopiert). */
export async function adoptOrphans(
  account: Account,
  accounts: Account[],
  files: Orphan[],
  onProgress: (done: number) => void,
): Promise<{ ok: number; failed: string[] }> {
  const path = orphanPath(account);
  const parent = await new PathResolver(accounts).ensure(account.id, path.split("/"));
  let ok = 0;
  let done = 0;
  const failed: string[] = [];
  await mapPool(files, DRIVE_PARALLEL, async (f) => {
    try {
      await addParent(account.id, f.drive_id, parent);
      ok++;
    } catch (e) {
      failed.push(`${f.name}: ${e instanceof Error ? e.message : String(e)}`);
    }
    onProgress(++done);
  });
  await writeLog("move", `${ok} Datei${ok === 1 ? "" : "en"} ohne Ordner nach „${path}“ geholt`, {
    konto: account.email,
    ...(failed.length ? { fehler: failed.slice(0, 50) } : {}),
  }).catch(() => undefined);
  await syncAccounts([account.id]).catch(() => undefined);
  return { ok, failed };
}

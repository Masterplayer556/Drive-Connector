// „Mit mir geteilt“: Fotos, Videos und Ordner, die andere Leute für eines der Konten freigegeben haben.
// Sie gehören nicht zum Pool (der Index enthält nur eigene Dateien) – die App zeigt sie nur an.
import { FOLDER_MIME, type SharedFile } from "./google";
import type { Item } from "./types";

export interface SharedEntry {
  item: Item;
  /** Wer es freigegeben hat (Name oder E-Mail), falls Google es verrät */
  from: string | null;
  /** Wann es freigegeben wurde bzw. zuletzt geändert (für die Reihenfolge) */
  at: number;
}

/** EXIF-Zeit „2023:05:01 14:22:11“ → ISO (wie im Sync: Kamera-Uhrzeit, „Z“ nur als Platzhalter). */
function exifToIso(value?: string): string | null {
  const m = value && /^(\d{4}):(\d{2}):(\d{2})[ T](\d{2}):(\d{2}):(\d{2})/.exec(value);
  if (!m) return null;
  const iso = `${m[1]}-${m[2]}-${m[3]}T${m[4]}:${m[5]}:${m[6]}Z`;
  return Number.isNaN(Date.parse(iso)) ? null : iso;
}

function dimensions(f: SharedFile): { width: number | null; height: number | null } {
  const m = f.imageMediaMetadata ?? f.videoMediaMetadata;
  const w = Number(m?.width) || null;
  const h = Number(m?.height) || null;
  if (!w || !h) return { width: null, height: null };
  return (Number(f.imageMediaMetadata?.rotation) || 0) % 2 === 1 ? { width: h, height: w } : { width: w, height: h };
}

export function toSharedEntry(f: SharedFile, accountId: string, parentId: string | null): SharedEntry {
  const person = f.sharingUser ?? f.owners?.[0];
  const time = (s?: string) => (s ? Date.parse(s) : NaN);
  const at = [time(f.sharedWithMeTime), time(f.modifiedTime), time(f.createdTime)].find((t) => !Number.isNaN(t)) ?? 0;
  return {
    item: {
      account_id: accountId,
      drive_id: f.id,
      name: f.name,
      is_folder: f.mimeType === FOLDER_MIME,
      mime_type: f.mimeType,
      parent_drive_id: parentId,
      size: f.size ? Number(f.size) : null,
      md5: null,
      taken_at: exifToIso(f.imageMediaMetadata?.time),
      ...dimensions(f),
      description: f.description ?? null,
      path: null,
      parent_key: null,
    },
    from: person?.displayName || person?.emailAddress || null,
    at,
  };
}

/**
 * Listen mehrerer Konten zusammenführen: Dieselbe Datei kann für mehrere Konten freigegeben sein → nur einmal
 * (beim ersten Konto). Was einem eigenen Konto gehört, ist schon im Pool und fällt auf der obersten Ebene weg
 * (z. B. ein Ordner, den du von Konto A für Konto B freigegeben hast). In einem fremden Ordner bleibt alles
 * sichtbar – auch Fotos, die du selbst hineingelegt hast.
 * Ordner nach Name, Fotos neueste zuerst (Aufnahmezeit, sonst Freigabezeit).
 */
export function mergeShared(
  lists: { accountId: string; files: SharedFile[] }[],
  ownEmails: string[],
  parentId: string | null = null,
): { folders: SharedEntry[]; files: SharedEntry[] } {
  const own = new Set(ownEmails.map((e) => e.toLowerCase()));
  const seen = new Set<string>();
  const folders: SharedEntry[] = [];
  const files: SharedEntry[] = [];
  for (const { accountId, files: list } of lists) {
    for (const f of list) {
      if (seen.has(f.id)) continue;
      seen.add(f.id);
      if (!parentId && f.owners?.some((o) => o.emailAddress && own.has(o.emailAddress.toLowerCase()))) continue;
      const e = toSharedEntry(f, accountId, parentId);
      (e.item.is_folder ? folders : files).push(e);
    }
  }
  folders.sort((a, b) => a.item.name.localeCompare(b.item.name, "de", { numeric: true }));
  const when = (e: SharedEntry) => (e.item.taken_at ? Date.parse(e.item.taken_at) : e.at);
  files.sort((a, b) => when(b) - when(a) || a.item.name.localeCompare(b.item.name, "de", { numeric: true }));
  return { folders, files };
}

// Gerätesicherung: Einstellungen, die nur auf dem Gerät liegen (Design, Live-Wetter, KI-Schalter …), zusätzlich
// in Supabase sichern (Tabelle device_backup, eine Zeile pro Geräteart).
// Grund: iOS löscht den ganzen App-Speicher, wenn die App vom Home-Bildschirm entfernt wird. Nach dem erneuten
// Hinzufügen und Anmelden holt die App die Einstellungen zurück.
//
// Jedes Gerät behält im Alltag seine eigenen Werte (das iPhone kann ein anderes Design haben als der PC).
// Zurückgeholt wird darum nur einmal – auf einem frisch eingerichteten Gerät – und nur von derselben Geräteart
// (iPhone von iPhone, PC von PC). Was dort schon eingestellt ist, bleibt.
import { applyFolderBlend, applyStillBackground, applyTheme, PREFS_EVENT, readFolderBlend, readPrefs, readStillBackground, THEME_EVENT } from "./theme";
import { refreshWeather, WEATHER_EVENT } from "./weather";
import { supabase } from "./supabase";

/** Was gesichert wird. Bewusst nicht: Zwischenspeicher, Prüfberichte, offline gesicherte Ordner, die App-Sperre. */
export const BACKUP_KEYS = [
  "drivepool.theme", // Design (inkl. Automatik hell/dunkel, „Jeden Tag neu“)
  "drivepool.folderBlend", // Ordnerfarben-Verlauf
  "drivepool.stillBg", // Hintergrund-Bewegung aus
  "drivepool.weather", // Live-Wetter an
  "drivepool.ai", // KI-Suche an
  "drivepool.ai.feedback", // 👍/👎-Knöpfe
  "drivepool.ai.model", // Modell
  "drivepool.ai.learner", // Lern-Gerät
  "drivepool.ai.kombi", // Kombi mit dem Standardmodell
  "drivepool.ai.mode", // Suchmodus (KI, Name, Text im Bild)
  "drivepool.upload.neuesteZuerst", // Upload-Vorschau: Neueste zuerst
] as const;

/** "restore" = frisch eingerichtet, Sicherung noch nicht geholt · "done" = Gerät hat seinen eigenen Stand */
const STATE_KEY = "drivepool.backup";
/** Zuletzt hochgeladener Stand (Geräteart + Werte) – unverändert wird nichts hochgeladen */
const SENT_KEY = "drivepool.backup.sent";
/** Merker, dass auf diesem Gerät schon einmal Konten geladen wurden (siehe cache.ts) */
const ACCOUNTS_KEY = "drivepool.accounts";
/** Wird ausgelöst, nachdem Einstellungen zurückgeholt wurden */
export const RESTORED_EVENT = "drivepool:restored";

export type DeviceKind = "iphone" | "ipad" | "android" | "mac" | "windows" | "linux" | "other";

/** Geräteart aus dem Browser (iPad meldet sich als Mac, hat aber einen Touchscreen). */
export function deviceKind(ua: string, platform = "", touchPoints = 0): DeviceKind {
  if (/iPhone|iPod/.test(ua)) return "iphone";
  if (/iPad/.test(ua) || (/Mac/.test(platform || ua) && touchPoints > 1)) return "ipad";
  if (/Android/.test(ua)) return "android";
  if (/Windows/.test(ua)) return "windows";
  if (/Mac/.test(platform || ua)) return "mac";
  if (/Linux|CrOS/.test(ua)) return "linux";
  return "other";
}

const thisDevice = (): DeviceKind =>
  deviceKind(navigator.userAgent, navigator.platform, (navigator as Navigator & { maxTouchPoints?: number }).maxTouchPoints ?? 0);

/** Aktueller Stand der gesicherten Einstellungen (fehlende Werte = Standard). */
export function snapshotOf(get: (key: string) => string | null): Record<string, string> {
  const out: Record<string, string> = {};
  for (const k of BACKUP_KEYS) {
    const v = get(k);
    if (v !== null) out[k] = v;
  }
  return out;
}

/** Was aus der Sicherung übernommen wird: nur bekannte Einstellungen, die auf dem Gerät noch fehlen. */
export function restorable(backup: unknown, has: (key: string) => boolean): Record<string, string> {
  if (!backup || typeof backup !== "object" || Array.isArray(backup)) return {};
  const out: Record<string, string> = {};
  for (const k of BACKUP_KEYS) {
    const v = (backup as Record<string, unknown>)[k];
    if (typeof v === "string" && v.length <= 2000 && !has(k)) out[k] = v;
  }
  return out;
}

/** Frisch eingerichtet = keine eigene Einstellung und noch nie Konten geladen. */
export function isFreshInstall(get: (key: string) => string | null): boolean {
  return get(ACCOUNTS_KEY) === null && BACKUP_KEYS.every((k) => get(k) === null);
}

const ls = {
  get: (k: string): string | null => {
    try {
      return localStorage.getItem(k);
    } catch {
      return null;
    }
  },
  set: (k: string, v: string) => {
    try {
      localStorage.setItem(k, v);
    } catch {
      /* ignorieren */
    }
  },
};

/** Ganz am Anfang aufrufen (vor dem ersten Schreiben einer Einstellung): ist das Gerät frisch eingerichtet? */
export function initDeviceBackup() {
  if (ls.get(STATE_KEY)) return;
  ls.set(STATE_KEY, isFreshInstall(ls.get) ? "restore" : "done");
}

/** Zurückgeholte Einstellungen sofort anwenden (Design, Wetter, KI). */
function applyRestored() {
  applyTheme(readPrefs(), true);
  applyFolderBlend(readFolderBlend());
  applyStillBackground(readStillBackground());
  window.dispatchEvent(new CustomEvent(PREFS_EVENT));
  window.dispatchEvent(new Event("drivepool-ai"));
  void refreshWeather();
  window.dispatchEvent(new CustomEvent(RESTORED_EVENT));
}

/** Frisch eingerichtet: Sicherung derselben Geräteart holen. Klappt es nicht (offline), beim nächsten Start nochmals. */
async function restoreIfFresh(): Promise<number> {
  if (ls.get(STATE_KEY) !== "restore") return 0;
  const { data, error } = await supabase.from("device_backup").select("data").eq("device", thisDevice()).maybeSingle();
  if (error) throw new Error(error.message);
  const put = restorable(data?.data, (k) => ls.get(k) !== null);
  for (const [k, v] of Object.entries(put)) ls.set(k, v);
  ls.set(STATE_KEY, "done");
  const n = Object.keys(put).length;
  if (n) applyRestored();
  return n;
}

let uploading: Promise<void> | null = null;
let timer: ReturnType<typeof setTimeout> | undefined;

/** Stand hochladen, falls er sich seit dem letzten Mal geändert hat. */
function upload(): Promise<void> {
  // Erst nach dem Zurückholen – sonst würde ein frisches Gerät die Sicherung mit leeren Werten überschreiben
  if (ls.get(STATE_KEY) !== "done") return Promise.resolve();
  uploading ??= (async () => {
    const device = thisDevice();
    const data = snapshotOf(ls.get);
    const sent = `${device}|${JSON.stringify(data)}`;
    if (ls.get(SENT_KEY) === sent) return;
    const { error } = await supabase
      .from("device_backup")
      .upsert({ device, data, updated_at: new Date().toISOString() }, { onConflict: "owner_id,device" });
    if (error) throw new Error(error.message);
    ls.set(SENT_KEY, sent);
  })()
    .catch((e) => console.warn("Gerätesicherung: Hochladen fehlgeschlagen", e))
    .finally(() => (uploading = null));
  return uploading;
}

/** Nach dem Ändern einer Einstellung: in Kürze sichern. */
export function backupSoon(delay = 2000) {
  clearTimeout(timer);
  timer = setTimeout(() => void upload(), delay);
}

let started = false;

/**
 * Nach dem Anmelden (Besitzer geprüft) einmal aufrufen: auf einem frisch eingerichteten Gerät die Sicherung
 * zurückholen, danach jede Änderung sichern. Gibt die Anzahl zurückgeholter Einstellungen zurück.
 */
export async function startDeviceBackup(): Promise<number> {
  if (started) return 0;
  started = true;
  for (const ev of [THEME_EVENT, PREFS_EVENT, WEATHER_EVENT, "drivepool-ai"]) window.addEventListener(ev, () => backupSoon());
  // Beim Verlassen der App sofort (iOS beendet sie im Hintergrund oft ohne Vorwarnung), sonst jede Minute nachsehen
  document.addEventListener("visibilitychange", () => document.visibilityState === "hidden" && void upload());
  setInterval(() => void upload(), 60_000);
  let restored = 0;
  try {
    restored = await restoreIfFresh();
  } catch (e) {
    console.warn("Gerätesicherung: Zurückholen fehlgeschlagen", e);
  }
  backupSoon(0);
  return restored;
}

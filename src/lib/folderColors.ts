// Eigene Ordnerfarben: einmal laden, im Speicher halten, Änderungen sofort an alle Ansichten melden.
// Reihenfolge: eigene Farbe → Farbe aus dem Namen.
import { useEffect, useState } from "react";
import { supabase } from "./supabase";
import { folderHue } from "./theme";

/** Auswahl für die Farbpalette (Farbtöne) */
export const FOLDER_HUES = [0, 22, 42, 95, 145, 175, 198, 220, 255, 280, 315, 340];

// Auch auf dem Gerät gemerkt: sofort da beim Start und ohne Netz (offline gesicherte Ordner behalten ihre Farbe)
const STORE_KEY = "drivepool.folderColors";

let colors: Map<string, number> | null = null;
/** Vom Server geladen (sonst nur der Stand vom Gerät) */
let fresh = false;
let loading: Promise<void> | null = null;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach((l) => l());

function stored(): Map<string, number> {
  if (colors) return colors;
  try {
    colors = new Map(Object.entries(JSON.parse(localStorage.getItem(STORE_KEY) ?? "{}") as Record<string, number>));
  } catch {
    colors = new Map();
  }
  return colors;
}
function persist() {
  try {
    localStorage.setItem(STORE_KEY, JSON.stringify(Object.fromEntries(stored())));
  } catch {
    /* ignorieren */
  }
}

function load(): Promise<void> {
  stored();
  if (fresh) return Promise.resolve();
  loading ??= (async () => {
    await null; // erst nach dem Merken von `loading` – sonst könnte ein sofortiger Fehler es nicht zurücksetzen
    try {
      const { data, error } = await supabase.from("folder_colors").select("path_key,hue");
      if (error) throw error;
      colors = new Map((data ?? []).map((r) => [r.path_key as string, r.hue as number]));
      fresh = true;
      persist();
      emit();
    } catch {
      // Kein Netz: gemerkte Farben bleiben, beim nächsten Mal wieder versuchen
      loading = null;
    }
  })();
  return loading;
}

/** Farbton eines Ordners: eigene Farbe, sonst aus dem Namen. */
export function hueOf(key: string, name: string): number {
  return stored().get(key) ?? folderHue(name);
}

export function customHue(key: string): number | null {
  return stored().get(key) ?? null;
}

export async function setFolderHue(key: string, hue: number | null): Promise<void> {
  await load();
  if (hue === null) {
    stored().delete(key);
    persist();
    emit();
    const { error } = await supabase.from("folder_colors").delete().eq("path_key", key);
    if (error) throw new Error(error.message);
  } else {
    stored().set(key, hue);
    persist();
    emit();
    const { error } = await supabase
      .from("folder_colors")
      .upsert({ path_key: key, hue, updated_at: new Date().toISOString() }, { onConflict: "owner_id,path_key" });
    if (error) throw new Error(error.message);
  }
}

/** Beim Umbenennen/Verschieben die Farbe mitnehmen (auch für Unterordner). */
export async function moveFolderHues(fromKey: string, toKey: string): Promise<void> {
  await load();
  const moves = [...stored()].filter(([k]) => k === fromKey || k.startsWith(fromKey + "/"));
  for (const [k, h] of moves) {
    await setFolderHue(k, null);
    await setFolderHue(toKey + k.slice(fromKey.length), h);
  }
}

/** React: neu zeichnen, sobald Farben geladen oder geändert wurden. */
export function useFolderColors(): number {
  const [v, setV] = useState(0);
  useEffect(() => {
    const l = () => setV((x) => x + 1);
    listeners.add(l);
    void load();
    return () => void listeners.delete(l);
  }, []);
  return v;
}

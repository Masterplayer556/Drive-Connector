// Live-Wetter für die Jahreszeiten-Designs: Regen, Schnee, Nebel, Gewitter und die genauen Sonnenzeiten vom Standort.
// Nur wenn eingeschaltet. Der Standort wird auf etwa 10 km gerundet und nur an Open-Meteo geschickt (ohne Schlüssel, ohne Konto).

export type WeatherKind =
  | "klar"
  | "wolkig"
  | "bedeckt"
  | "nebel"
  | "regen"
  | "schnee"
  | "gewitter";

export interface Weather {
  kind: WeatherKind;
  /** Sonnenaufgang und -untergang in Stunden (Ortszeit) */
  sun: [number, number];
  /** Temperatur in °C */
  temp: number;
  /** Zeitpunkt der Abfrage (ms) */
  at: number;
}

const ON_KEY = "drivepool.weather";
const DATA_KEY = "drivepool.weather.data";
export const WEATHER_EVENT = "drivepool:weather";
/** Neu abfragen nach 30 Minuten, nicht mehr verwenden nach 3 Stunden */
const REFRESH_MS = 30 * 60_000;
const STALE_MS = 3 * 60 * 60_000;

/** WMO-Wettercode → Art des Wetters */
export function weatherKind(code: number): WeatherKind {
  if (code === 0) return "klar";
  if (code <= 2) return "wolkig";
  if (code === 3) return "bedeckt";
  if (code === 45 || code === 48) return "nebel";
  if ((code >= 71 && code <= 77) || code === 85 || code === 86) return "schnee";
  if (code >= 95) return "gewitter";
  if ((code >= 51 && code <= 67) || (code >= 80 && code <= 82)) return "regen";
  return "wolkig";
}

/** „2026-12-05T08:07“ → 8.12 */
const hours = (iso: string) => {
  const m = /T(\d\d):(\d\d)/.exec(iso);
  return m ? Number(m[1]) + Number(m[2]) / 60 : NaN;
};

/** Antwort von Open-Meteo lesen (null bei unbrauchbarer Antwort) */
export function parseWeather(json: unknown, now = Date.now()): Weather | null {
  const j = json as {
    current?: { weather_code?: number; temperature_2m?: number };
    daily?: { sunrise?: string[]; sunset?: string[] };
  };
  const code = j?.current?.weather_code;
  const rise = hours(j?.daily?.sunrise?.[0] ?? "");
  const set = hours(j?.daily?.sunset?.[0] ?? "");
  if (typeof code !== "number" || !(rise < set)) return null;
  return {
    kind: weatherKind(code),
    sun: [Math.round(rise * 100) / 100, Math.round(set * 100) / 100],
    temp: Math.round(j.current?.temperature_2m ?? NaN),
    at: now,
  };
}

export function weatherOn(): boolean {
  try {
    return localStorage.getItem(ON_KEY) === "1";
  } catch {
    return false;
  }
}

/** Gespeichertes Wetter, solange eingeschaltet und frisch genug */
export function storedWeather(now = Date.now()): Weather | null {
  if (!weatherOn()) return null;
  try {
    const w = JSON.parse(
      localStorage.getItem(DATA_KEY) ?? "null",
    ) as Weather | null;
    return w && now - w.at < STALE_MS ? w : null;
  } catch {
    return null;
  }
}

const announce = () => window.dispatchEvent(new CustomEvent(WEATHER_EVENT));

/** Einschalten fragt nach dem Standort; ohne Erlaubnis bleibt es aus. */
export async function setWeatherOn(
  on: boolean,
): Promise<"ok" | "denied" | "error"> {
  try {
    if (!on) {
      localStorage.removeItem(ON_KEY);
      localStorage.removeItem(DATA_KEY);
      announce();
      return "ok";
    }
    localStorage.setItem(ON_KEY, "1");
  } catch {
    return "error";
  }
  const r = await refreshWeather(true);
  if (r !== "ok") {
    try {
      localStorage.removeItem(ON_KEY);
    } catch {
      /* ignorieren */
    }
  }
  announce();
  return r;
}

const position = () =>
  new Promise<GeolocationPosition>((resolve, reject) => {
    if (!navigator.geolocation) return reject(new Error("kein Standort"));
    navigator.geolocation.getCurrentPosition(resolve, reject, {
      enableHighAccuracy: false,
      maximumAge: 6 * 60 * 60_000,
      timeout: 15_000,
    });
  });

let running: Promise<"ok" | "denied" | "error"> | null = null;

/** Wetter holen, wenn eingeschaltet und die letzte Abfrage älter als 30 Minuten ist (force: sofort). */
export function refreshWeather(
  force = false,
): Promise<"ok" | "denied" | "error"> {
  if (!weatherOn()) return Promise.resolve("ok");
  const last = storedWeather();
  if (!force && last && Date.now() - last.at < REFRESH_MS)
    return Promise.resolve("ok");
  running ??= (async () => {
    try {
      let pos: GeolocationPosition;
      try {
        pos = await position();
      } catch (e) {
        return (e as GeolocationPositionError)?.code === 1 ? "denied" : "error";
      }
      // auf 0.1° runden (etwa 10 km) – genauer braucht das Wetter nicht
      const lat = pos.coords.latitude.toFixed(1);
      const lon = pos.coords.longitude.toFixed(1);
      const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&current=weather_code,temperature_2m&daily=sunrise,sunset&timezone=auto&forecast_days=1`;
      const res = await fetch(url);
      if (!res.ok) return "error";
      const w = parseWeather(await res.json());
      if (!w) return "error";
      localStorage.setItem(DATA_KEY, JSON.stringify(w));
      announce();
      return "ok";
    } catch {
      return "error";
    } finally {
      running = null;
    }
  })();
  return running;
}

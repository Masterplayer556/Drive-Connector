// Live-Wetter für Herbst und Glühwürmchen (seine Nacht-Version):
// Regen, Schnee, Nebel, Gewitter, Wolken und starker Wind vom Standort. Nur wenn in der Design-Wahl eingeschaltet.
// Der Standort wird auf etwa 10 km gerundet und nur an Open-Meteo geschickt (ohne Schlüssel, ohne Konto).
// Ergebnis: data-weather (und data-wind="stark") an <html>, die Szenen reagieren per CSS darauf.

export type WeatherKind =
  | "klar"
  | "wolkig"
  | "bedeckt"
  | "nebel"
  | "regen"
  | "schnee"
  | "gewitter";

export const WEATHER_KINDS: WeatherKind[] = [
  "klar",
  "wolkig",
  "bedeckt",
  "nebel",
  "regen",
  "schnee",
  "gewitter",
];

export interface Weather {
  kind: WeatherKind;
  /** Temperatur in °C */
  temp: number;
  /** Wind in km/h */
  wind: number;
  /** Zeitpunkt der Abfrage (ms) */
  at: number;
}

/** Designs, deren Szene auf das Wetter reagiert */
export const WEATHER_THEMES = ["herbst", "gluehwurm"];

/** Ab dieser Windstärke (km/h) gilt es als stürmisch: Laub fliegt waagrechter, Halme biegen sich */
export const WINDY_KMH = 30;

const ON_KEY = "drivepool.weather";
const DATA_KEY = "drivepool.weather.data";
/**
 * Gemerkter Ort (auf 0.1° gerundet). Eine App auf dem Home-Bildschirm des iPhones vergisst die
 * Standort-Erlaubnis bei jedem Start – darum wird der Standort nur beim Einschalten (oder auf Wunsch)
 * bestimmt und danach dieser Ort verwendet. Sonst fragte iOS bei jedem Öffnen nach.
 */
const PLACE_KEY = "drivepool.weather.place";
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

/** Antwort von Open-Meteo lesen (null bei unbrauchbarer Antwort) */
export function parseWeather(json: unknown, now = Date.now()): Weather | null {
  const c = (
    json as {
      current?: {
        weather_code?: number;
        temperature_2m?: number;
        wind_speed_10m?: number;
      };
    }
  )?.current;
  if (typeof c?.weather_code !== "number") return null;
  const num = (v: unknown) => (typeof v === "number" ? Math.round(v) : 0);
  return {
    kind: weatherKind(c.weather_code),
    temp: num(c.temperature_2m),
    wind: num(c.wind_speed_10m),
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
    ) as Partial<Weather> | null;
    if (!w || !WEATHER_KINDS.includes(w.kind as WeatherKind)) return null;
    if (typeof w.at !== "number" || now - w.at >= STALE_MS) return null;
    return {
      kind: w.kind as WeatherKind,
      temp: w.temp ?? 0,
      wind: w.wind ?? 0,
      at: w.at,
    };
  } catch {
    return null;
  }
}

/** Wetter an die Seite schreiben (Attribute an <html>) */
export function applyWeather(w: Weather | null = storedWeather()) {
  const root = document.documentElement;
  if (w) root.dataset.weather = w.kind;
  else delete root.dataset.weather;
  if (w && w.wind >= WINDY_KMH) root.dataset.wind = "stark";
  else delete root.dataset.wind;
}

const announce = () => {
  applyWeather();
  window.dispatchEvent(new CustomEvent(WEATHER_EVENT));
};

/** Einschalten fragt nach dem Standort; ohne Erlaubnis bleibt es aus. */
export async function setWeatherOn(
  on: boolean,
): Promise<"ok" | "denied" | "error"> {
  try {
    if (!on) {
      localStorage.removeItem(ON_KEY);
      localStorage.removeItem(DATA_KEY);
      localStorage.removeItem(PLACE_KEY);
      announce();
      return "ok";
    }
    localStorage.setItem(ON_KEY, "1");
  } catch {
    return "error";
  }
  const r = await refreshWeather(true, true);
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

export interface Place {
  lat: string;
  lon: string;
}

/** Gemerkter Ort (null = noch keiner) */
export function storedPlace(): Place | null {
  try {
    const p = JSON.parse(localStorage.getItem(PLACE_KEY) ?? "null") as Partial<Place> | null;
    const ok = (v: unknown) => typeof v === "string" && /^-?\d{1,3}\.\d$/.test(v);
    return p && ok(p.lat) && ok(p.lon) ? { lat: p.lat!, lon: p.lon! } : null;
  } catch {
    return null;
  }
}

let running: Promise<"ok" | "denied" | "error"> | null = null;

/**
 * Wetter holen, wenn eingeschaltet und die letzte Abfrage älter als 30 Minuten ist (force: sofort).
 * Den Standort fragt es nur ab, wenn `locate` gesetzt ist (Einschalten, „Standort aktualisieren“) oder noch
 * kein Ort gemerkt ist – sonst gilt der gemerkte Ort, ohne Nachfrage.
 */
export function refreshWeather(
  force = false,
  locate = false,
): Promise<"ok" | "denied" | "error"> {
  if (!weatherOn()) return Promise.resolve("ok");
  const last = storedWeather();
  if (!force && last && Date.now() - last.at < REFRESH_MS)
    return Promise.resolve("ok");
  running ??= (async () => {
    try {
      let place = locate ? null : storedPlace();
      if (!place) {
        let pos: GeolocationPosition;
        try {
          pos = await position();
        } catch (e) {
          return (e as GeolocationPositionError)?.code === 1 ? "denied" : "error";
        }
        // auf 0.1° runden (etwa 10 km) – genauer braucht das Wetter nicht
        place = { lat: pos.coords.latitude.toFixed(1), lon: pos.coords.longitude.toFixed(1) };
        localStorage.setItem(PLACE_KEY, JSON.stringify(place));
      }
      const { lat, lon } = place;
      const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&current=weather_code,temperature_2m,wind_speed_10m&timezone=auto&forecast_days=1`;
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

/** Standort neu bestimmen (z. B. umgezogen, in den Ferien) – fragt nach der Erlaubnis */
export async function relocateWeather(): Promise<"ok" | "denied" | "error"> {
  const r = await refreshWeather(true, true);
  announce();
  return r;
}

/** Einmal beim Start: gespeichertes Wetter sofort zeigen, dann alle 10 Minuten und beim Zurückkehren in die App nachsehen */
export function initWeather() {
  applyWeather();
  const tick = () => {
    applyWeather();
    void refreshWeather();
  };
  void refreshWeather();
  setInterval(tick, 10 * 60_000);
  document.addEventListener(
    "visibilitychange",
    () => document.visibilityState === "visible" && tick(),
  );
}

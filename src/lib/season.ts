// Jahreszeiten-Designs: welche Jahreszeit, welcher Feiertag und welche Tageszeit gerade ist.
// Wechsel fliessend: in den drei Wochen vor dem 1. März / Juni / September / Dezember
// kündigt sich die nächste Jahreszeit an (erster Schnee Ende November, Schneeglöckchen Ende Februar …).
import {
  refreshWeather,
  storedWeather,
  WEATHER_EVENT,
  type WeatherKind,
} from "./weather";

/** Designs, deren Hintergrund der Jahreszeit folgt */
export const SEASON_THEMES: string[] = [
  "jahreszeit",
  "jahreszeiten",
  "gluehwurm",
];

export type Season = "fruehling" | "sommer" | "herbst" | "winter";
export type Holiday = "advent" | "weihnachten" | "silvester" | "ostern";
export type Daypart = "morgen" | "tag" | "abend" | "nacht";
export type SeasonPin = "auto" | Season;

export const SEASONS: { id: Season; label: string }[] = [
  { id: "fruehling", label: "Frühling" },
  { id: "sommer", label: "Sommer" },
  { id: "herbst", label: "Herbst" },
  { id: "winter", label: "Winter" },
];

export interface SeasonState {
  season: Season;
  /** Die nächste Jahreszeit kündigt sich an (nur in den Übergangswochen) */
  next: Season | null;
  /** Fortschritt des Übergangs 0 … 1 */
  t: number;
  holiday: Holiday | null;
  /** Brennende Adventskerzen 0 … 4 */
  advent: number;
  daypart: Daypart;
  /** Live-Wetter am Standort (nur wenn eingeschaltet) */
  weather?: WeatherKind | null;
}

/** Tage vor dem Wechsel, in denen sich die nächste Jahreszeit ankündigt */
export const TRANSITION_DAYS = 21;
const DAY = 86_400_000;
/** Monat (0 = Januar), mit dem die Jahreszeit beginnt */
const START: [Season, number][] = [
  ["fruehling", 2],
  ["sommer", 5],
  ["herbst", 8],
  ["winter", 11],
];

const midnight = (y: number, m: number, d: number) =>
  new Date(y, m, d).getTime();
const dayStart = (date: Date) =>
  midnight(date.getFullYear(), date.getMonth(), date.getDate());

function meteoSeason(date: Date): {
  season: Season;
  next: Season;
  nextStart: number;
} {
  const m = date.getMonth();
  const i = m >= 11 || m < 2 ? 3 : m < 5 ? 0 : m < 8 ? 1 : 2;
  const [next, nm] = START[(i + 1) % 4];
  const y = date.getFullYear() + (nm < m ? 1 : 0);
  return { season: START[i][0], next, nextStart: midnight(y, nm, 1) };
}

/** Ostersonntag (gregorianisch, Algorithmus nach Meeus/Jones/Butcher) */
export function easterSunday(year: number): Date {
  const a = year % 19;
  const b = Math.floor(year / 100);
  const c = year % 100;
  const d = Math.floor(b / 4);
  const e = b % 4;
  const f = Math.floor((b + 8) / 25);
  const g = Math.floor((b - f + 1) / 3);
  const h = (19 * a + b - d - g + 15) % 30;
  const i = Math.floor(c / 4);
  const k = c % 4;
  const l = (32 + 2 * e + 2 * i - h - k) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const month = Math.floor((h + l - 7 * m + 114) / 31);
  const day = ((h + l - 7 * m + 114) % 31) + 1;
  return new Date(year, month - 1, day);
}

/** Erster Advent: vierter Sonntag vor Weihnachten */
export function firstAdvent(year: number): Date {
  const xmas = new Date(year, 11, 25);
  const back = xmas.getDay() === 0 ? 7 : xmas.getDay();
  return new Date(year, 11, 25 - back - 21);
}

/** Feiertag am Datum (nur die, die die Szene schmücken) */
export function holidayAt(date: Date): {
  holiday: Holiday | null;
  advent: number;
} {
  const y = date.getFullYear();
  const m = date.getMonth();
  const d = date.getDate();
  const today = dayStart(date);
  if (m === 11 && d >= 24 && d <= 26)
    return { holiday: "weihnachten", advent: 4 };
  if ((m === 11 && d === 31) || (m === 0 && d === 1))
    return { holiday: "silvester", advent: 0 };
  const adv = firstAdvent(y).getTime();
  if (today >= adv && m === 11 && d < 24)
    return {
      holiday: "advent",
      advent: Math.min(4, 1 + Math.floor((today - adv) / (7 * DAY))),
    };
  if (today >= adv && m === 10) return { holiday: "advent", advent: 1 };
  const easter = dayStart(easterSunday(y));
  // Karfreitag bis Ostermontag
  if (today >= easter - 2 * DAY && today <= easter + DAY)
    return { holiday: "ostern", advent: 0 };
  return { holiday: null, advent: 0 };
}

/** Feiertag passt zur gezeigten Jahreszeit? (kein Christbaum im festgehaltenen Sommer) */
const HOLIDAY_SEASON: Record<Holiday, Season> = {
  advent: "winter",
  weihnachten: "winter",
  silvester: "winter",
  ostern: "fruehling",
};

/**
 * Ungefährer Sonnenauf- und -untergang je Monat (Mitteleuropa, Ortszeit mit Sommerzeit), in Stunden.
 * Mit Live-Wetter kommen später die genauen Zeiten vom Standort.
 */
const SUN: [number, number][] = [
  [8.1, 17],
  [7.6, 17.7],
  [6.9, 18.4],
  [6.8, 20.1],
  [6, 20.8],
  [5.5, 21.4],
  [5.8, 21.3],
  [6.4, 20.6],
  [7.2, 19.6],
  [7.9, 18.6],
  [7.4, 17],
  [8.1, 16.7],
];

export function daypartAt(
  date: Date,
  sun: [number, number] = SUN[date.getMonth()],
): Daypart {
  const h = date.getHours() + date.getMinutes() / 60;
  const [rise, set] = sun;
  if (h < rise - 0.6 || h >= set + 0.9) return "nacht";
  if (h < rise + 2) return "morgen";
  if (h >= set - 1.8) return "abend";
  return "tag";
}

/** Alles zusammen; mit festgehaltener Jahreszeit kein Übergang und nur passende Feiertage. */
export function seasonState(
  date = new Date(),
  pin: SeasonPin = "auto",
  sun?: [number, number],
): SeasonState {
  const daypart = daypartAt(date, sun);
  const { holiday, advent } = holidayAt(date);
  if (pin !== "auto") {
    const fits = holiday && HOLIDAY_SEASON[holiday] === pin;
    return {
      season: pin,
      next: null,
      t: 0,
      holiday: fits ? holiday : null,
      advent: fits ? advent : 0,
      daypart,
    };
  }
  const { season, next, nextStart } = meteoSeason(date);
  const left = (nextStart - date.getTime()) / DAY;
  const inTransition = left <= TRANSITION_DAYS;
  return {
    season,
    next: inTransition ? next : null,
    t: inTransition ? Math.round((1 - left / TRANSITION_DAYS) * 100) / 100 : 0,
    holiday,
    advent,
    daypart,
  };
}

// ---- Einstellung „Jahreszeit festhalten“ ----

const KEY = "drivepool.season";
export const SEASON_EVENT = "drivepool:season";

export function readSeasonPin(): SeasonPin {
  try {
    const v = localStorage.getItem(KEY);
    return v && SEASONS.some((s) => s.id === v) ? (v as Season) : "auto";
  } catch {
    return "auto";
  }
}

export function saveSeasonPin(pin: SeasonPin) {
  try {
    if (pin === "auto") localStorage.removeItem(KEY);
    else localStorage.setItem(KEY, pin);
  } catch {
    /* ignorieren */
  }
  applySeason();
}

/** Für Tests und Vorschau: Datum und Wetter vorgeben (?date=2026-12-24T18:00&weather=schnee im Testaufbau) */
let fixedDate: Date | null = null;
let fixedWeather: WeatherKind | null = null;
export const setSeasonDate = (d: Date | null, w: WeatherKind | null = null) => {
  fixedDate = d;
  fixedWeather = w;
  applySeason();
};

let current: SeasonState = seasonState(new Date(), "auto");
export const currentSeason = () => current;

/** Zustand an die Seite schreiben (Attribute an <html>) und melden */
export function applySeason() {
  const live = storedWeather();
  const s: SeasonState = {
    ...seasonState(fixedDate ?? new Date(), readSeasonPin(), live?.sun),
    weather: fixedWeather ?? live?.kind ?? null,
  };
  current = s;
  const root = document.documentElement;
  if (s.weather) root.dataset.weather = s.weather;
  else delete root.dataset.weather;
  root.dataset.season = s.season;
  root.dataset.daypart = s.daypart;
  if (s.next) root.dataset.seasonTo = s.next;
  else delete root.dataset.seasonTo;
  if (s.holiday) root.dataset.holiday = s.holiday;
  else delete root.dataset.holiday;
  root.style.setProperty("--season-t", String(s.t));
  window.dispatchEvent(new CustomEvent(SEASON_EVENT, { detail: s }));
}

/** Einmal beim Start: sofort anwenden, dann alle 5 Minuten und beim Zurückkehren in die App */
export function initSeason() {
  applySeason();
  const tick = () => {
    applySeason();
    void refreshWeather();
  };
  window.addEventListener(WEATHER_EVENT, applySeason);
  void refreshWeather();
  setInterval(tick, 5 * 60_000);
  document.addEventListener(
    "visibilitychange",
    () => document.visibilityState === "visible" && tick(),
  );
}

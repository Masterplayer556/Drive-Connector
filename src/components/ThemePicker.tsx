import { useEffect, useRef, useState } from "react";
import {
  BLEND_DEFAULT,
  BLEND_MAX,
  dayKey,
  PREFS_EVENT,
  readFolderBlend,
  readPrefs,
  readStillBackground,
  resolveTheme,
  rollThemes,
  saveFolderBlend,
  savePrefs,
  saveStillBackground,
  THEMES,
  type ThemeId,
  type ThemeInfo,
  type ThemePrefs,
} from "../lib/theme";
import {
  currentSeason,
  readSeasonPin,
  saveSeasonPin,
  SEASON_EVENT,
  SEASON_THEMES,
  SEASONS,
  type SeasonPin,
} from "../lib/season";
import {
  setWeatherOn,
  storedWeather,
  weatherOn,
  type WeatherKind,
} from "../lib/weather";
import Icon from "./Icon";
import Segmented from "./Segmented";

const nameOf = (id: ThemeId) => THEMES.find((t) => t.id === id)?.name ?? id;

/** Kleine Ansicht der Startseite im jeweiligen Design: Titel, Speicher-Karte mit Ring, Archiv & Privat. */
export function ThemePreview({ t }: { t: ThemeInfo }) {
  const p = t.preview;
  const r = p.radius;
  return (
    <div className={`theme-preview tp-${t.id}`} style={{ background: p.bg }}>
      <i
        style={{
          width: 70,
          height: 70,
          left: -14,
          top: -20,
          background: p.blobs[0],
        }}
      />
      <i
        style={{
          width: 60,
          height: 60,
          right: -10,
          top: 0,
          background: p.blobs[1],
        }}
      />
      <i
        style={{
          width: 60,
          height: 60,
          left: 40,
          bottom: -30,
          background: p.blobs[2],
        }}
      />
      {p.overlay && (
        <span className="tp-overlay" style={{ background: p.overlay }} />
      )}
      <span className="tp-title" style={{ background: p.title }} />
      <span
        className="tp-card"
        style={{
          background: p.card,
          boxShadow: p.cardShadow,
          borderRadius: r + 2,
        }}
      >
        <span className="tp-ring" style={{ background: p.ring }} />
        <span className="tp-lines">
          <span style={{ background: p.line, width: "70%" }} />
          <span style={{ background: p.line, width: "45%", opacity: 0.7 }} />
        </span>
      </span>
      <span className="tp-areas">
        {p.areas.map((a, i) => (
          <span
            key={i}
            style={{ background: a, boxShadow: p.areaShadow, borderRadius: r }}
          />
        ))}
      </span>
    </div>
  );
}

const LIGHT = THEMES.filter((t) => t.light);
const DARK = THEMES.filter((t) => !t.light);

/** Designs einer Art (hell oder dunkel); ein früher gewähltes Design der anderen Art bleibt vorne sichtbar. */
const withSelected = (list: ThemeInfo[], selected: ThemeId) =>
  list.some((t) => t.id === selected)
    ? list
    : [...THEMES.filter((t) => t.id === selected), ...list];

/**
 * Leiste mit Designs zum Durchwischen – ohne Einrasten: ein kräftiger Wisch fliegt bis ans Ende.
 * Das gewählte Design wird beim Öffnen in die Mitte geholt.
 */
function ThemeStrip({
  themes,
  selected,
  onPick,
  label,
  rolled = 0,
}: {
  themes: ThemeInfo[];
  selected: ThemeId;
  onPick: (id: ThemeId) => void;
  label: string;
  /** Zählt bei jedem Würfeln hoch → das neue Design gleitet in die Mitte */
  rolled?: number;
}) {
  const strip = useRef<HTMLDivElement>(null);
  const first = useRef(true);
  useEffect(() => {
    const el = strip.current;
    const card = el?.querySelector<HTMLElement>(".theme-card.on");
    if (el && card) {
      const left = card.offsetLeft - (el.clientWidth - card.offsetWidth) / 2;
      if (first.current || !el.scrollTo) el.scrollLeft = left;
      else el.scrollTo({ left, behavior: "smooth" });
    }
    first.current = false;
    // nur beim Öffnen und nach dem Würfeln – nicht bei jedem Antippen herumspringen
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [rolled]);
  return (
    <div className="theme-strip" ref={strip} role="listbox" aria-label={label}>
      {themes.map((t) => {
        const on = selected === t.id;
        return (
          <button
            key={t.id}
            role="option"
            aria-selected={on}
            className={`theme-card ${on ? "on" : ""}`}
            onClick={() => onPick(t.id)}
          >
            <ThemePreview t={t} />
            <div className="theme-meta">
              <strong>{t.name}</strong>
              <span>{t.description}</span>
            </div>
            {on && (
              <span className="theme-check">
                <Icon name="check" size={14} />
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}

/** Alles zu Design & Farbe: Designs, Automatisch hell/dunkel (eigene Wahl), Ordnerfarben, Hintergrund-Bewegung. */
export default function ThemePicker() {
  const [prefs, setPrefs] = useState<ThemePrefs>(readPrefs);
  const [blend, setBlend] = useState(readFolderBlend);
  const [still, setStill] = useState(readStillBackground);
  const changeBlend = (v: number) => {
    setBlend(v);
    saveFolderBlend(v);
  };

  const [rolled, setRolled] = useState(0);

  const update = (next: ThemePrefs) => {
    setPrefs(next);
    savePrefs(next);
  };
  // Automatik aus: das gerade sichtbare Design bleibt (kein Sprung)
  const toggleAuto = (auto: boolean) =>
    update(
      auto
        ? { ...prefs, auto }
        : { ...prefs, auto, theme: resolveTheme(prefs) },
    );
  /** Einmal würfeln: ein anderes Design als jetzt (mit Automatik je eines für hell und dunkel) */
  const roll = (base: ThemePrefs = prefs) => {
    update({ ...rollThemes(base), day: dayKey() });
    setRolled((n) => n + 1);
  };
  // „Jeden Tag neu“ einschalten würfelt gleich das erste Mal
  const toggleDaily = (daily: boolean) =>
    daily ? roll({ ...prefs, daily }) : update({ ...prefs, daily });
  // Mitternacht vorbei, während die Seite offen ist → neue Wahl übernehmen
  useEffect(() => {
    const on = () => {
      setPrefs(readPrefs());
      setRolled((n) => n + 1);
    };
    window.addEventListener(PREFS_EVENT, on);
    return () => window.removeEventListener(PREFS_EVENT, on);
  }, []);

  return (
    <>
      <div className="section-title">
        <span>Hell & Dunkel</span>
      </div>
      <label className="switch-row glass" style={{ margin: "4px 18px 0" }}>
        <span>
          <strong>Automatisch hell/dunkel</strong>
          <div className="muted small">
            {prefs.auto
              ? `Hell → ${nameOf(prefs.light)}, dunkel → ${nameOf(prefs.dark)}`
              : "Folgt dem Erscheinungsbild des iPhones"}
          </div>
        </span>
        <span className="switch">
          <input
            type="checkbox"
            checked={prefs.auto}
            onChange={(e) => toggleAuto(e.target.checked)}
          />
          <span />
        </span>
      </label>

      <div
        className="switch-row glass roll-row"
        style={{ margin: "10px 18px 0" }}
      >
        <label className="roll-daily">
          <span>
            <strong>Jeden Tag ein neues Design</strong>
            <div className="muted small">
              {!prefs.daily
                ? prefs.auto
                  ? "Würfelt täglich ein helles und ein dunkles Design"
                  : "Würfelt täglich ein Design aus allen"
                : prefs.auto
                  ? `Heute: ${nameOf(prefs.light)} (hell) und ${nameOf(prefs.dark)} (dunkel)`
                  : `Heute: ${nameOf(prefs.theme)}`}
            </div>
          </span>
          <span className="switch">
            <input
              type="checkbox"
              checked={prefs.daily}
              onChange={(e) => toggleDaily(e.target.checked)}
            />
            <span />
          </span>
        </label>
        <button className="btn block roll-btn" onClick={() => roll()}>
          <Icon name="dice" size={18} /> Jetzt würfeln
        </button>
      </div>

      {prefs.auto ? (
        <>
          <div className="section-title">
            <span>☀︎ Bei hellem iPhone</span>
            <span className="faint">{nameOf(prefs.light)}</span>
          </div>
          <ThemeStrip
            themes={withSelected(LIGHT, prefs.light)}
            rolled={rolled}
            label="Design bei hellem iPhone"
            selected={prefs.light}
            onPick={(light) => update({ ...prefs, light })}
          />
          <div className="section-title">
            <span>☾ Bei dunklem iPhone</span>
            <span className="faint">{nameOf(prefs.dark)}</span>
          </div>
          <ThemeStrip
            themes={withSelected(DARK, prefs.dark)}
            rolled={rolled}
            label="Design bei dunklem iPhone"
            selected={prefs.dark}
            onPick={(dark) => update({ ...prefs, dark })}
          />
        </>
      ) : (
        <>
          <div className="section-title">
            <span>☀︎ Helle Designs</span>
            <span className="faint">{LIGHT.length}</span>
          </div>
          <ThemeStrip
            themes={LIGHT}
            rolled={rolled}
            label="Helle Designs"
            selected={prefs.theme}
            onPick={(theme) => update({ ...prefs, theme })}
          />
          <div className="section-title">
            <span>☾ Dunkle Designs</span>
            <span className="faint">{DARK.length}</span>
          </div>
          <ThemeStrip
            themes={DARK}
            rolled={rolled}
            label="Dunkle Designs"
            selected={prefs.theme}
            onPick={(theme) => update({ ...prefs, theme })}
          />
        </>
      )}

      {(prefs.auto ? [prefs.light, prefs.dark] : [prefs.theme]).some((id) =>
        SEASON_THEMES.includes(id),
      ) && <SeasonPinRow />}

      <div className="section-title">
        <span>Farben</span>
      </div>
      <div className="slider-row glass" style={{ margin: "4px 18px 0" }}>
        <div className="slider-head">
          <span className="blend-preview" aria-hidden="true">
            {[200, 330].map((h) => (
              <span
                key={h}
                className="folder-icon"
                style={{ ["--h" as string]: h }}
              >
                <Icon name="folder" size={15} />
              </span>
            ))}
          </span>
          <span>
            <strong>Ordnerfarben-Verlauf</strong>
            <div className="muted small">
              {blend === 0
                ? "Aus – einfarbig"
                : `Übergang in einen zweiten Farbton (${blend}°)`}
            </div>
          </span>
          <span className="switch">
            <input
              type="checkbox"
              checked={blend > 0}
              onChange={(e) =>
                changeBlend(e.target.checked ? BLEND_DEFAULT : 0)
              }
              aria-label="Verlauf ein/aus"
            />
            <span />
          </span>
        </div>
        <input
          type="range"
          className="slider"
          min={0}
          max={BLEND_MAX}
          step={5}
          value={blend}
          style={{ ["--fill" as string]: `${(blend / BLEND_MAX) * 100}%` }}
          onChange={(e) => changeBlend(Number(e.target.value))}
          aria-label="Stärke des Ordnerfarben-Verlaufs"
        />
      </div>
      <p className="faint small design-hint">
        <Icon name="info" size={14} /> Einzelne Ordner einfärben: Ordner
        gedrückt halten → Farbe.
      </p>

      <div className="section-title">
        <span>Bewegung</span>
      </div>
      <label className="switch-row glass" style={{ margin: "4px 18px 0" }}>
        <span>
          <strong>Hintergrund bewegen</strong>
          <div className="muted small">
            Nordlicht, Sonne, Raster … – aus spart etwas Akku
          </div>
        </span>
        <span className="switch">
          <input
            type="checkbox"
            checked={!still}
            onChange={(e) => {
              setStill(!e.target.checked);
              saveStillBackground(!e.target.checked);
            }}
          />
          <span />
        </span>
      </label>
    </>
  );
}

const HOLIDAY_LABEL = {
  advent: "Advent",
  weihnachten: "Weihnachten",
  silvester: "Silvester",
  ostern: "Ostern",
} as const;
const seasonName = (id: string) =>
  SEASONS.find((x) => x.id === id)?.label ?? id;

/** Jahreszeiten-Designs: automatisch nach Datum oder eine Jahreszeit festhalten */
function SeasonPinRow() {
  const [pin, setPin] = useState<SeasonPin>(readSeasonPin);
  const [now, setNow] = useState(currentSeason);
  useEffect(() => {
    const on = () => setNow(currentSeason());
    window.addEventListener(SEASON_EVENT, on);
    return () => window.removeEventListener(SEASON_EVENT, on);
  }, []);
  const change = (v: SeasonPin) => {
    setPin(v);
    saveSeasonPin(v);
  };
  const parts = [seasonName(now.season)];
  if (now.next) parts.push(`${seasonName(now.next)} kündigt sich an`);
  if (now.holiday)
    parts.push(
      now.holiday === "advent"
        ? `${now.advent}. Advent`
        : HOLIDAY_LABEL[now.holiday],
    );
  return (
    <>
      <div className="section-title">
        <span>Jahreszeit</span>
        <span className="faint">
          {pin === "auto" ? "Automatisch" : "Festgehalten"}
        </span>
      </div>
      <div
        className="slider-row glass season-pin"
        style={{ margin: "4px 18px 0" }}
      >
        <Segmented
          options={[
            { value: "auto" as SeasonPin, label: "Auto" },
            ...SEASONS.map((x) => ({
              value: x.id as SeasonPin,
              label: x.label,
            })),
          ]}
          value={pin}
          onChange={change}
        />
        <div className="muted small">
          Jetzt: {parts.join(" · ")}
          {pin === "auto" &&
            " – wechselt fliessend mit dem Datum, Licht folgt der Tageszeit"}
        </div>
      </div>
      <WeatherRow />
    </>
  );
}

const WEATHER_LABEL: Record<WeatherKind, string> = {
  klar: "klar",
  wolkig: "leicht bewölkt",
  bedeckt: "bedeckt",
  nebel: "Nebel",
  regen: "Regen",
  schnee: "Schnee",
  gewitter: "Gewitter",
};

/** Live-Wetter: Regen, Schnee, Nebel und Gewitter vom Standort in die Szene holen */
function WeatherRow() {
  const [on, setOn] = useState(weatherOn);
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState("");
  const [, setTick] = useState(0);
  useEffect(() => {
    const again = () => setTick((n) => n + 1);
    window.addEventListener(SEASON_EVENT, again);
    return () => window.removeEventListener(SEASON_EVENT, again);
  }, []);
  const toggle = async (next: boolean) => {
    setBusy(true);
    setNote("");
    const r = await setWeatherOn(next);
    setBusy(false);
    setOn(weatherOn());
    if (r === "denied")
      setNote(
        "Standort nicht erlaubt – in den Einstellungen des iPhones für die App freigeben.",
      );
    else if (r === "error")
      setNote("Wetter gerade nicht erreichbar – später nochmal versuchen.");
  };
  const w = on ? storedWeather() : null;
  return (
    <label className="switch-row glass" style={{ margin: "10px 18px 0" }}>
      <span>
        <strong>Live-Wetter</strong>
        <div className="muted small">
          {note ||
            (busy
              ? "Standort und Wetter werden abgefragt …"
              : w
                ? `Jetzt draussen: ${WEATHER_LABEL[w.kind]}, ${w.temp}° – Sonnenauf- und -untergang vom Standort`
                : "Regen, Schnee, Nebel und Gewitter vom Standort (auf etwa 10 km gerundet, über Open-Meteo)")}
        </div>
      </span>
      <span className="switch">
        <input
          type="checkbox"
          checked={on}
          disabled={busy}
          onChange={(e) => void toggle(e.target.checked)}
        />
        <span />
      </span>
    </label>
  );
}

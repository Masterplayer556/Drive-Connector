import { useEffect, useState } from "react";
import { currentSeason, SEASON_EVENT, SEASON_THEMES } from "../lib/season";
import { useThemeId } from "../lib/useTheme";

/**
 * Logo „Ein Tropfen fällt in den Pool“ im Stil des aktiven Designs (beim Einloggen, Entsperren und Start).
 * Jahreszeiten-Designs zeigen das Logo der aktuellen Jahreszeit. Fehlt eine Datei, bleibt das normale Logo.
 */
/** Bei geänderten Logos erhöhen – der Service Worker hält Dateien unter icons/ sonst fest */
const VERSION = 1;

export default function ThemeLogo({ className }: { className?: string }) {
  const theme = useThemeId();
  const [season, setSeason] = useState(() => currentSeason().season);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const on = () => setSeason(currentSeason().season);
    window.addEventListener(SEASON_EVENT, on);
    return () => window.removeEventListener(SEASON_EVENT, on);
  }, []);
  const name =
    theme === "gluehwurm" || !SEASON_THEMES.includes(theme)
      ? theme
      : `jahreszeit-${season}`;
  useEffect(() => setFailed(false), [name]);
  return (
    <img
      src={
        failed
          ? "./icons/icon-192.png"
          : `./icons/designs/${name}.svg?v=${VERSION}`
      }
      alt=""
      className={className}
      onError={() => setFailed(true)}
    />
  );
}

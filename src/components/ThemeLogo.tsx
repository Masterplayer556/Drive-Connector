import { useEffect, useState } from "react";
import { useThemeId } from "../lib/useTheme";

/**
 * Logo „Ein Tropfen fällt in den Pool“ im Stil des aktiven Designs (beim Einloggen, Entsperren und Start).
 * Fehlt eine Datei, bleibt das normale Logo.
 */
/** Bei geänderten Logos erhöhen – der Service Worker hält Dateien unter icons/ sonst fest */
const VERSION = 2;

export default function ThemeLogo({ className }: { className?: string }) {
  const theme = useThemeId();
  const [failed, setFailed] = useState(false);
  useEffect(() => setFailed(false), [theme]);
  return (
    <img
      src={
        failed
          ? "./icons/icon-192.png"
          : `./icons/designs/${theme}.svg?v=${VERSION}`
      }
      alt=""
      className={className}
      onError={() => setFailed(true)}
    />
  );
}

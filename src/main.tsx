import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import ErrorBoundary from "./components/ErrorBoundary";
import { answerVideoTokenRequests } from "./lib/google";
import { reloadOnce } from "./lib/reload";
import { initDeviceBackup } from "./lib/deviceBackup";
import { initScrollLock } from "./lib/scrollLock";
import { initTheme, loadThemeCss, readPrefs, resolveTheme } from "./lib/theme";
import { initWeather } from "./lib/weather";
import "./styles.css";

initDeviceBackup(); // vor allem anderen: frisch eingerichtetes Gerät erkennen (Gerätesicherung)
// Das Stylesheet des gewählten Designs vor dem ersten Zeichnen (die übrigen Designs erst bei Bedarf)
await loadThemeCss(resolveTheme(readPrefs()));
initTheme();
initWeather();
initScrollLock();
answerVideoTokenRequests();

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <ErrorBoundary full>
      <App />
    </ErrorBoundary>
  </StrictMode>,
);

// Nach einem App-Update fehlt der alten Seite ein Programmteil → einmal neu laden (sonst zeigt der Fehler-Fang den Knopf)
window.addEventListener("vite:preloadError", (event) => {
  if (reloadOnce()) event.preventDefault();
});

if (import.meta.env.PROD && "serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./sw.js").catch(() => undefined);
  });
}

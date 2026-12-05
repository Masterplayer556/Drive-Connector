// Universell: Solange ein Fenster offen ist (Sheet, Menü, Dialog, Foto-Ansicht), bewegt sich die Seite
// dahinter nicht mehr. Auf dem iPhone scrollte sonst beim Wischen im Fenster oft die Seite dahinter mit
// (z. B. der Ordner, in dem „Hochladen“ gedrückt wurde).
const OVERLAYS = ".sheet-backdrop, .modal-backdrop, .menu-backdrop, .viewer, .lock-screen";

let lockedAt: number | null = null;

/** Ist gerade ein Fenster offen (Seite dahinter gesperrt)? */
export const isScrollLocked = () => lockedAt !== null;

// Sperren über overflow: hidden an html und body (iOS 16+). Früher wurde der body auf „position: fixed“
// gesetzt – damit mass iOS als App auf dem Home-Bildschirm alle Fenster um den Home-Balken zu kurz, unten
// blieb ein Streifen in der Farbe des Seitenhintergrunds. Die Scroll-Position bleibt so ohnehin stehen.
function lock() {
  if (lockedAt !== null) return;
  lockedAt = window.scrollY;
  document.documentElement.classList.add("scroll-locked");
}

function unlock() {
  if (lockedAt === null) return;
  const y = lockedAt;
  lockedAt = null;
  document.documentElement.classList.remove("scroll-locked");
  if (Math.abs(window.scrollY - y) > 1) nativeScrollTo(0, y);
}

/** Art des obersten Fensters → Farbe der Seite dahinter (styles.css, html[data-overlay]) */
function overlayKind(top: Element | null): string | null {
  if (!top) return document.querySelector(".lock-screen") ? "lock" : null;
  if (top.classList.contains("viewer")) return "viewer";
  if (top.classList.contains("sheet-backdrop")) return "sheet";
  if (top.classList.contains("modal-backdrop")) return "modal";
  return "menu";
}

const nativeScrollTo = window.scrollTo.bind(window) as (x: number, y: number) => void;

/**
 * Oberstes offenes Fenster: ein Dialog liegt immer oben, sonst das zuletzt geöffnete
 * (Fenster und Foto-Ansicht hängen in der Reihenfolge des Öffnens im Dokument).
 */
export function topOverlay(): Element | null {
  const modal = document.querySelector(".modal-backdrop");
  if (modal) return modal;
  const all = document.querySelectorAll(".sheet-backdrop, .menu-backdrop, .viewer");
  return all[all.length - 1] ?? null;
}

/** Esc schliesst das oberste Fenster (wie ein Tipp daneben). Die Foto-Ansicht kümmert sich selbst darum. */
function onEscape(e: KeyboardEvent) {
  if (e.key !== "Escape" || e.defaultPrevented || document.body.classList.contains("drag-moving")) return;
  const top = topOverlay();
  if (!top || top.classList.contains("viewer")) return;
  e.preventDefault();
  (top as HTMLElement).click();
}

/** Einmal beim Start aufrufen: beobachtet, ob ein Fenster offen ist. */
export function initScrollLock() {
  // Springt die App während eines offenen Fensters woandershin (z. B. Ordner öffnen → nach oben),
  // gilt diese Stelle nach dem Schliessen – nicht die alte
  window.scrollTo = ((a?: ScrollToOptions | number, b?: number) => {
    const top = typeof a === "object" ? a?.top : b;
    if (lockedAt !== null) {
      if (typeof top === "number") lockedAt = top;
      return;
    }
    if (typeof a === "object") window.scroll(a);
    else nativeScrollTo(a ?? 0, b ?? 0);
  }) as typeof window.scrollTo;
  window.addEventListener("keydown", onEscape);
  window.addEventListener("hashchange", () => {
    if (lockedAt !== null) lockedAt = 0;
  });
  let queued = false;
  const check = () => {
    queued = false;
    if (document.querySelector(OVERLAYS)) lock();
    else unlock();
    const kind = overlayKind(topOverlay());
    const root = document.documentElement;
    if (kind) root.dataset.overlay = kind;
    else delete root.dataset.overlay;
  };
  new MutationObserver(() => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(check);
  }).observe(document.body, { childList: true, subtree: true });
  // Anmelden, Code, Entsperren: die Seite passt genau auf den Bildschirm. iOS lässt sie nach dem Zuklappen
  // der Tastatur manchmal hochgeschoben stehen – unten bleibt dann ein Streifen frei. → zurück an den Anfang
  const settle = () => {
    if (!document.querySelector(".auth")) return;
    const a = document.activeElement;
    if (a instanceof HTMLInputElement || a instanceof HTMLTextAreaElement) return;
    if (window.scrollY !== 0 || (window.visualViewport?.offsetTop ?? 0) !== 0) nativeScrollTo(0, 0);
  };
  document.addEventListener("focusout", () => setTimeout(settle, 80));
  window.visualViewport?.addEventListener("resize", () => setTimeout(settle, 80));
}

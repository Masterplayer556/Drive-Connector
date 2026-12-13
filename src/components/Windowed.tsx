import { useLayoutEffect, useRef, useState, type CSSProperties, type ReactNode } from "react";
import { isScrollLocked } from "../lib/scrollLock";

/** So weit (px) über und unter dem Bildschirm wird schon gezeichnet – beim normalen Scrollen sieht man nie einen Platzhalter */
const MARGIN = 1200;
/**
 * So lange (ms) muss eine Karte in der Nähe bleiben, bevor sie gezeichnet wird. Beim schnellen Vorbeiwischen
 * entstehen so keine Karten (und keine Vorschau-Downloads), die gleich wieder verschwinden.
 */
const SETTLE_MS = 90;

type Listener = (near: boolean, height: number) => void;
const listeners = new WeakMap<Element, Listener>();
let observer: IntersectionObserver | null = null;

/** Ein gemeinsamer Beobachter für alle Karten (wie bei den Vorschaubildern) */
function watch(el: Element, cb: Listener) {
  observer ??= new IntersectionObserver(
    (entries) => {
      for (const e of entries) listeners.get(e.target)?.(e.isIntersecting, e.boundingClientRect.height);
    },
    { rootMargin: `${MARGIN}px 0px` },
  );
  listeners.set(el, cb);
  observer.observe(el);
  return () => {
    listeners.delete(el);
    observer?.unobserve(el);
  };
}

/**
 * Zeichnet den Inhalt nur, solange er in der Nähe des Bildschirms ist – sonst einen leeren Platzhalter in
 * derselben Höhe (die Scroll-Position bleibt so stabil). Für lange Listen mit vielen Bildern: auf dem iPhone
 * kostet jede gezeichnete Karte Grafikspeicher (Vorschaubilder, Glas, Scroll-Leiste), bei hunderten
 * gleichzeitig beendet iOS die Seite („Ein Problem ist aufgetreten“).
 *
 * `estimate`: geschätzte Höhe (px, mit Abständen), solange die Karte noch nie gezeichnet wurde.
 */
export default function Windowed({
  children,
  estimate,
  className,
  style,
}: {
  children: ReactNode;
  estimate: number;
  className?: string;
  style?: CSSProperties;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [near, setNear] = useState(false);
  /** Zuletzt gemessene Höhe (bzw. die Schätzung) – so hoch ist der Platzhalter */
  const height = useRef(estimate);

  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    // Was beim ersten Zeichnen schon im Bild (oder knapp daneben) ist, sofort zeigen – ohne aufblitzende Platzhalter
    const r = el.getBoundingClientRect();
    if (r.bottom > -MARGIN && r.top < window.innerHeight + MARGIN) setNear(true);
    let timer = 0;
    const stop = watch(el, (on, h) => {
      window.clearTimeout(timer);
      if (on) {
        timer = window.setTimeout(() => setNear(true), SETTLE_MS);
        return;
      }
      // Beim Verlassen ist der Inhalt noch gezeichnet → echte Höhe merken
      if (h > 0) height.current = h;
      setNear(false);
    });
    return () => {
      window.clearTimeout(timer);
      stop();
    };
  }, []);

  // Inhalt eben erschienen und anders hoch als der Platzhalter: liegt die Karte über dem Bildschirm,
  // würde alles Sichtbare springen → um den Unterschied mitscrollen (vor dem Zeichnen, also unsichtbar)
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el || !near) return;
    const h = el.offsetHeight;
    const delta = h - height.current;
    height.current = h;
    if (delta && !isScrollLocked() && el.getBoundingClientRect().top < 0) window.scrollBy(0, delta);
  }, [near]);

  return (
    <div
      ref={ref}
      className={`windowed ${className ?? ""}`}
      style={near ? style : { ...style, height: height.current }}
    >
      {near ? children : null}
    </div>
  );
}

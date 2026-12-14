// „Sieht gleich aus“ – Bildpunkt-Prüfung, bevor etwas zum Löschen vorgeschlagen wird.
//
// Das kleine Abbild (32×32, siehe lookalike.ts) findet Kandidaten, übersieht aber kleine Unterschiede:
// Serienbilder, ein geschlossenes Auge, eine retuschierte Stelle. Darum wird jedes Foto einer Gruppe mit dem
// besten (dem, das bleibt) Bildpunkt für Bildpunkt verglichen – in der Auflösung des kleineren der beiden
// (höchstens PIXEL_MAX, normale Handyfotos also in voller Auflösung).
//
// Gemessen wird in kleinen Blöcken (4×4 Punkte) der mittlere Unterschied, mit Vorzeichen: Rauschen vom
// Neu-Komprimieren hebt sich im Block weitgehend auf, ein echter Unterschied nicht. Der Wert wird an der
// Struktur des Blocks gemessen (in Gras und Laub rauscht JPEG stärker als im Himmel). Helligkeit und Farbe
// getrennt: JPEG speichert Farbe nur in halber Auflösung und viel gröber – bei stark komprimierten Kopien
// (WhatsApp & Co.) rauscht die Farbe an Kanten so stark wie eine echte kleine Änderung. Kleine Änderungen
// (Punkt, Augen zu, Serienbild, Text) zeigen sich aber in der Helligkeit; die Farbe hat nur eine weite Grenze.
// Dazu zwei Gesamtwerte: Verrutschen (ganzes Bild verschoben, gedreht) und Helligkeit/Farbe des ganzen Bildes.
//
// Drei Urteile – „gleich“ nur mit klarem Abstand:
//   same      jeder Block innerhalb des Rauschens einer guten Kopie → darf vorausgewählt werden
//   different deutlicher Unterschied → gehört nicht in die Gruppe
//   unsure    dazwischen (z. B. stark komprimierte WhatsApp-Kopie) → selbst vergleichen, nichts vorausgewählt
//
// Schwellen an 16 Testfotos: gute Kopien (neu gespeichert, verkleinert, WebP …) und Paare wie in einer echten
// Sammlung (zwei WhatsApp-Kopien in 1280/1600/2048 px, weitergeleitet, 800 px …) gegen Punkt 3 px, Augen zu,
// Serienbild, kleiner Text, 1 px verschoben, 4 % heller, Screenshots mit anderer Uhrzeit. „Gleich“ wurde keine
// sichtbare Änderung – nur unsichtbare (2-px-Punkt hell auf hell, Retusche in der Farbe der Umgebung), die im
// Rauschen einer stark komprimierten Kopie grundsätzlich nicht zu erkennen sind.

/** Höchstens so gross (längste Seite) wird verglichen – grössere Bilder werden dafür verkleinert */
export const PIXEL_MAX = 4096;
/** Vorschaubilder von Google (wenn das Original nicht geladen werden kann) */
export const THUMB_MAX = 2000;
/** Kantenlänge eines Vergleichsblocks */
const BLOCK = 4;
/** Zeilen pro Streifen beim Auslesen (spart Speicher: nie das ganze Bild als Pixel auf einmal) */
const STRIPE = 256;
/** Zusätzliche Zeilen über/unter einem Streifen beim Verkleinern (sonst Nähte zwischen den Streifen) */
const MARGIN = 4;

/** Bis hierher (Helligkeit je Block, an der Struktur gemessen) ist es dasselbe Bild */
export const SAME_K = 2.6;
/**
 * Strenger über Googles Vorschauen (beide neu komprimiert, Original nicht ladbar): dort lag ein dunkler
 * 3-px-Punkt eines 3000-px-Fotos bei 2,2–2,7.
 */
export const SAME_K_THUMB = 2.0;
/** Ab hier sicher anders */
export const DIFF_K = 16;
/** Farbe je Block: weite Grenze (Farbe rauscht bei JPEG viel stärker) */
export const SAME_KC = 8;
/** Verrutscht? 99,9 % der 8×8-Blöcke (Helligkeit) bis hierher → nein */
export const SAME_SPREAD = 6;
export const DIFF_SPREAD = 20;
/** Gesamthelligkeit/-farbe (0–255) */
export const SAME_SHIFT = 1.5;
export const DIFF_SHIFT = 3;

export type Verdict = "same" | "different" | "unsure";

/** Stelle mit grossem Unterschied (Mitte, 0–1 relativ zur Bildgrösse) */
export type Spot = [x: number, y: number];

export interface PixelResult {
  verdict: Verdict;
  /** Grösster Blockwert der Helligkeit (an der Struktur gemessen) */
  k: number;
  /** Grösster Blockwert der Farbe */
  kc: number;
  /** 99,9 %-Wert der 8×8-Blöcke (verrutscht?) */
  spread: number;
  /** Grösste Abweichung der Gesamthelligkeit eines Farbkanals */
  shift: number;
  /** Auffälligste Stellen (höchstens 3) – zum gezielten Vergleichen */
  spots: Spot[];
}

/** Urteil aus den Messwerten */
export function judge(k: number, spread: number, shift: number, kc = 0, sameK = SAME_K): Verdict {
  if (!(k >= 0) || !(spread >= 0) || !(shift >= 0) || !(kc >= 0)) return "unsure"; // NaN: nicht messbar
  if (k > DIFF_K || spread > DIFF_SPREAD || shift > DIFF_SHIFT) return "different";
  if (k <= sameK && kc <= SAME_KC && spread <= SAME_SPREAD && shift <= SAME_SHIFT) return "same";
  return "unsure";
}

/** Startpunkte von Blöcken der Grösse b über n Punkte – der letzte bündig am Rand (so zählt jeder Punkt) */
function starts(n: number, b: number): number[] {
  const out: number[] = [];
  for (let s = 0; s + b <= n; s += b) out.push(s);
  if (n >= b && out[out.length - 1] + b < n) out.push(n - b);
  return out;
}

/** Zeilenbereiche der Streifen (jeder mindestens 8 Zeilen, damit ganze Blöcke hineinpassen) */
export function stripes(h: number, rows = STRIPE): [number, number][] {
  const out: [number, number][] = [];
  for (let s = 0; s < h; s += rows) {
    let e = Math.min(h, s + rows);
    if (h - e < 8) e = h;
    out.push([s, e]);
    if (e === h) break;
  }
  return out;
}

const TOP = 24;
const round3 = (v: number) => Math.round(v * 1000) / 1000;

/**
 * Vergleicht zwei gleich grosse Bilder (Breite w, Höhe h) streifenweise: add() je Streifen mit den Zeilen
 * [y0, y1) beider Bilder als RGBA, zuletzt result(). Rein rechnerisch (getestet).
 */
export class PixelCompare {
  private sum = [0, 0, 0];
  private count = 0;
  private b8: Float32Array;
  private n8 = 0;
  private best: { k: number; x: number; y: number }[] = [];
  private kMax = 0;
  private kcMax = 0;
  private cols4: number[];
  private cols8: number[];

  constructor(
    readonly w: number,
    readonly h: number,
    /** Grenze für „gleich“ (Helligkeit) */
    private sameK = SAME_K,
  ) {
    this.cols4 = starts(w, BLOCK);
    this.cols8 = starts(w, 8);
    this.b8 = new Float32Array(Math.max(1, this.cols8.length * starts(h, 8).length));
  }

  add(a: ArrayLike<number>, b: ArrayLike<number>, y0: number, y1: number) {
    const w = this.w;
    const rows = y1 - y0;
    // Gesamthelligkeit je Kanal
    for (let i = 0, n = rows * w * 4; i < n; i += 4) {
      this.sum[0] += a[i] - b[i];
      this.sum[1] += a[i + 1] - b[i + 1];
      this.sum[2] += a[i + 2] - b[i + 2];
    }
    this.count += rows * w;
    // 4×4-Blöcke: Unterschied in Helligkeit und Farbe, an der Struktur gemessen (das ruhigere Bild zählt)
    for (const by of starts(rows, BLOCK)) {
      for (const bx of this.cols4) {
        let dy = 0;
        let dcb = 0;
        let dcr = 0;
        let sa = 0;
        let sa2 = 0;
        let sb = 0;
        let sb2 = 0;
        for (let y = by; y < by + BLOCK; y++) {
          let i = (y * w + bx) * 4;
          for (let x = 0; x < BLOCK; x++, i += 4) {
            const r = a[i] - b[i];
            const g = a[i + 1] - b[i + 1];
            const bl = a[i + 2] - b[i + 2];
            dy += 0.299 * r + 0.587 * g + 0.114 * bl;
            dcb += -0.1687 * r - 0.3313 * g + 0.5 * bl;
            dcr += 0.5 * r - 0.4187 * g - 0.0813 * bl;
            const la = 0.299 * a[i] + 0.587 * a[i + 1] + 0.114 * a[i + 2];
            const lb = 0.299 * b[i] + 0.587 * b[i + 1] + 0.114 * b[i + 2];
            sa += la;
            sa2 += la * la;
            sb += lb;
            sb2 += lb * lb;
          }
        }
        const n = BLOCK * BLOCK;
        const va = Math.max(0, sa2 / n - (sa / n) ** 2);
        const vb = Math.max(0, sb2 / n - (sb / n) ** 2);
        const norm = n * (2 + 0.25 * Math.sqrt(Math.min(va, vb)));
        const k = Math.abs(dy) / norm;
        const kc = Math.max(Math.abs(dcb), Math.abs(dcr)) / norm;
        if (k > this.kMax) this.kMax = k;
        if (kc > this.kcMax) this.kcMax = kc;
        // Auffällige Stellen: Helligkeit, Farbe mit ihrer weiteren Grenze gewichtet
        this.remember(Math.max(k, (kc * SAME_K) / SAME_KC), bx + BLOCK / 2, y0 + by + BLOCK / 2);
      }
    }
    // 8×8-Blöcke (Helligkeit): ist das ganze Bild verrutscht?
    for (const by of starts(rows, 8)) {
      for (const bx of this.cols8) {
        let dy = 0;
        for (let y = by; y < by + 8; y++) {
          let i = (y * w + bx) * 4;
          for (let x = 0; x < 8; x++, i += 4) {
            dy += 0.299 * (a[i] - b[i]) + 0.587 * (a[i + 1] - b[i + 1]) + 0.114 * (a[i + 2] - b[i + 2]);
          }
        }
        if (this.n8 < this.b8.length) this.b8[this.n8++] = Math.abs(dy) / 64;
      }
    }
  }

  private remember(k: number, x: number, y: number) {
    const best = this.best;
    if (best.length < TOP) {
      best.push({ k, x, y });
      return;
    }
    let lo = 0;
    for (let i = 1; i < best.length; i++) if (best[i].k < best[lo].k) lo = i;
    if (k > best[lo].k) best[lo] = { k, x, y };
  }

  result(): PixelResult {
    const shift = this.count ? Math.max(...this.sum.map((s) => Math.abs(s) / this.count)) : NaN;
    const b8 = this.b8.subarray(0, this.n8).sort();
    const spread = b8.length && this.n8 ? b8[Math.min(b8.length - 1, Math.floor(0.999 * b8.length))] : NaN;
    const k = this.count ? this.kMax : NaN;
    const kc = this.count ? this.kcMax : NaN;
    // Bis zu 3 auseinanderliegende Stellen, die auffälligste zuerst
    const spots: Spot[] = [];
    const far = 0.08 * Math.max(this.w, this.h);
    for (const c of [...this.best].sort((p, q) => q.k - p.k)) {
      if (spots.length >= 3 || c.k <= SAME_K * 0.5) break;
      if (spots.some(([x, y]) => Math.hypot(x * this.w - c.x, y * this.h - c.y) < far)) continue;
      spots.push([round3(c.x / this.w), round3(c.y / this.h)]);
    }
    return { verdict: judge(k, spread, shift, kc, this.sameK), k, kc, spread, shift, spots };
  }
}

/** Zwei ganze, gleich grosse Bilder vergleichen (Tests, kleine Bilder) */
export function compareRGBA(a: ArrayLike<number>, b: ArrayLike<number>, w: number, h: number): PixelResult {
  const c = new PixelCompare(w, h);
  c.add(a, b, 0, h);
  return c.result();
}

/** Gleiches Seitenverhältnis (±1 %, Rundung beim Verkleinern)? Ein Ausschnitt ist nicht dasselbe Bild. */
export const sameAspect = (wa: number, ha: number, wb: number, hb: number) =>
  Math.abs(wa / ha - wb / hb) <= 0.01 * Math.max(wa / ha, wb / hb);

/** Vergleichsgrösse: die des kleineren Bildes, höchstens `max` (längste Seite) */
export function compareSize(wa: number, ha: number, wb: number, hb: number, max: number): [number, number] {
  const w = Math.min(wa, wb);
  const h = Math.min(ha, hb);
  const s = Math.min(1, max / Math.max(w, h));
  return [Math.max(1, Math.round(w * s)), Math.max(1, Math.round(h * s))];
}

// ---- Bilder lesen (Browser) ----

type AnyCanvas = HTMLCanvasElement | OffscreenCanvas;
type Ctx = CanvasRenderingContext2D | OffscreenCanvasRenderingContext2D;

function canvas(w: number, h: number): AnyCanvas {
  if (typeof OffscreenCanvas !== "undefined") return new OffscreenCanvas(w, h);
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c;
}

function ctx2d(c: AnyCanvas, read = false): Ctx {
  const x = c.getContext("2d", read ? { willReadFrequently: true } : undefined) as Ctx | null;
  if (!x) throw new Error("Zeichenfläche nicht verfügbar");
  x.imageSmoothingEnabled = true;
  x.imageSmoothingQuality = "high";
  return x;
}

/** Zeichenflächen sofort leeren (Safari: feste Obergrenze für alle Zeichenflächen zusammen) */
function release(cs: AnyCanvas[]) {
  for (const c of cs) {
    c.width = 0;
    c.height = 0;
  }
  cs.length = 0;
}

/** Bilddatei lesen – mit der Ausrichtung aus den EXIF-Daten */
export async function decodeImage(blob: Blob): Promise<ImageBitmap> {
  const bmp = await createImageBitmap(blob, { imageOrientation: "from-image" });
  if (!bmp.width || !bmp.height) {
    bmp.close();
    throw new Error("leeres Bild");
  }
  return bmp;
}

/**
 * Liest ein Bild streifenweise in Grösse w×h. Grosse Bilder werden zuerst in Halbierungsschritten
 * verkleinert (sonst lässt Safari beim starken Verkleinern Bildpunkte aus).
 */
class Reader {
  private made: AnyCanvas[] = [];
  private src: CanvasImageSource;
  private sw: number;
  private sh: number;
  private x: Ctx;

  constructor(
    bmp: ImageBitmap,
    private w: number,
    private h: number,
  ) {
    let cur: CanvasImageSource = bmp;
    let cw = bmp.width;
    let ch = bmp.height;
    while (cw / 2 >= w && ch / 2 >= h) {
      const c = canvas(Math.round(cw / 2), Math.round(ch / 2));
      this.made.push(c);
      ctx2d(c).drawImage(cur, 0, 0, c.width, c.height);
      cur = c as CanvasImageSource;
      cw = c.width;
      ch = c.height;
    }
    this.src = cur;
    this.sw = cw;
    this.sh = ch;
    const out = canvas(w, STRIPE + 2 * MARGIN + 8);
    this.made.push(out);
    this.x = ctx2d(out, true);
  }

  /** Zeilen [y0, y1) als RGBA */
  rows(y0: number, y1: number): Uint8ClampedArray {
    const top = Math.max(0, y0 - MARGIN);
    const bottom = Math.min(this.h, y1 + MARGIN);
    const sy = this.sh / this.h;
    const x = this.x;
    x.fillStyle = "#fff"; // Durchsichtiges zählt als Weiss
    x.fillRect(0, 0, this.w, bottom - top);
    x.drawImage(this.src, 0, top * sy, this.sw, (bottom - top) * sy, 0, 0, this.w, bottom - top);
    return x.getImageData(0, y0 - top, this.w, y1 - y0).data;
  }

  close() {
    release(this.made);
  }
}

const pause = () => new Promise<void>((r) => setTimeout(r, 0));

/**
 * Zwei Bilddateien Bildpunkt für Bildpunkt vergleichen – in der Grösse des kleineren (höchstens `max`).
 * Wirft, wenn sich eines nicht lesen lässt.
 */
export async function comparePictures(
  a: Blob,
  b: Blob,
  max = PIXEL_MAX,
  signal?: AbortSignal,
  sameK = SAME_K,
): Promise<PixelResult> {
  const open: { close(): void }[] = [];
  try {
    const ba = await decodeImage(a);
    open.push(ba);
    const bb = await decodeImage(b);
    open.push(bb);
    if (!sameAspect(ba.width, ba.height, bb.width, bb.height)) {
      return { verdict: "different", k: Infinity, kc: Infinity, spread: Infinity, shift: 0, spots: [] };
    }
    const [w, h] = compareSize(ba.width, ba.height, bb.width, bb.height, max);
    const ra = new Reader(ba, w, h);
    open.push(ra);
    const rb = new Reader(bb, w, h);
    open.push(rb);
    const cmp = new PixelCompare(w, h, sameK);
    for (const [y0, y1] of stripes(h)) {
      if (signal?.aborted) throw new DOMException("abgebrochen", "AbortError");
      cmp.add(ra.rows(y0, y1), rb.rows(y0, y1), y0, y1);
      await pause(); // Bedienung bleibt flüssig
    }
    return cmp.result();
  } finally {
    for (const o of open) o.close();
  }
}

/**
 * Ausschnitte um die auffälligen Stellen aus beiden Bildern (zum Vergleichen mit dem Auge):
 * pro Stelle zwei gleich grosse Bilder (PNG).
 */
export async function cropSpots(a: Blob, b: Blob, spots: Spot[], px = 360): Promise<[Blob, Blob][]> {
  const bmps: ImageBitmap[] = [];
  const made: AnyCanvas[] = [];
  try {
    const ba = await decodeImage(a);
    bmps.push(ba);
    const bb = await decodeImage(b);
    bmps.push(bb);
    const out: [Blob, Blob][] = [];
    for (const [sx, sy] of spots) {
      const pair: Blob[] = [];
      for (const bmp of [ba, bb]) {
        // Ausschnitt: 10 % der kürzeren Seite (mindestens 48 Punkte) um die Stelle herum
        const side = Math.min(bmp.width, bmp.height, Math.max(48, Math.round(0.1 * Math.min(bmp.width, bmp.height))));
        const x0 = Math.min(Math.max(0, Math.round(sx * bmp.width - side / 2)), bmp.width - side);
        const y0 = Math.min(Math.max(0, Math.round(sy * bmp.height - side / 2)), bmp.height - side);
        const c = canvas(px, px);
        made.push(c);
        const x = ctx2d(c);
        x.fillStyle = "#fff";
        x.fillRect(0, 0, px, px);
        x.drawImage(bmp, x0, y0, side, side, 0, 0, px, px);
        pair.push(await toBlob(c));
      }
      out.push([pair[0], pair[1]]);
    }
    return out;
  } finally {
    for (const b of bmps) b.close();
    release(made);
  }
}

function toBlob(c: AnyCanvas): Promise<Blob> {
  if ("convertToBlob" in c) return c.convertToBlob({ type: "image/png" });
  return new Promise((res, rej) => c.toBlob((b) => (b ? res(b) : rej(new Error("Bild nicht erstellt"))), "image/png"));
}

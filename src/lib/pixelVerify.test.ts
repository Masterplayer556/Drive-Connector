import { describe, expect, it } from "vitest";
import { compareRGBA, compareSize, judge, PixelCompare, SAME_K_THUMB, sameAspect, stripes } from "./pixelVerify";

/** Graues Bild mit leichtem Verlauf (RGBA) */
function picture(w: number, h: number, f: (x: number, y: number) => number = (x, y) => 90 + ((x + 2 * y) % 40)) {
  const p = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      const v = f(x, y);
      p[i] = v;
      p[i + 1] = v;
      p[i + 2] = v;
      p[i + 3] = 255;
    }
  return p;
}
const W = 203; // nicht durch 4 teilbar: auch der Rand zählt
const H = 141;

/** Pseudozufall, wiederholbar */
function noise(seed: number) {
  let s = seed;
  return () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) % 5) - 2; // -2 … 2
}

function dot(p: Uint8ClampedArray, w: number, cx: number, cy: number, size: number, delta: number) {
  const q = p.slice();
  for (let y = cy; y < cy + size; y++)
    for (let x = cx; x < cx + size; x++) for (let c = 0; c < 3; c++) q[(y * w + x) * 4 + c] += delta;
  return q;
}

describe("Bildpunkt-Vergleich", () => {
  const a = picture(W, H);

  it("identisch → gleich", () => {
    const r = compareRGBA(a, a.slice(), W, H);
    expect(r.verdict).toBe("same");
    expect(r.k).toBe(0);
    expect(r.spots).toEqual([]);
  });

  it("Rauschen wie beim Neu-Speichern → gleich", () => {
    const n = noise(7);
    const b = a.map((v, i) => (i % 4 === 3 ? v : v + n()));
    expect(compareRGBA(a, b, W, H).verdict).toBe("same");
  });

  it("kleiner Punkt (3×3) → nicht gleich, Stelle wird gefunden", () => {
    const b = dot(a, W, 120, 70, 3, 60);
    const r = compareRGBA(a, b, W, H);
    expect(r.verdict).not.toBe("same");
    expect(r.spots.length).toBeGreaterThan(0);
    const [x, y] = r.spots[0];
    expect(Math.abs(x * W - 121.5)).toBeLessThan(5);
    expect(Math.abs(y * H - 71.5)).toBeLessThan(5);
  });

  it("leichte Retusche auf glatter Fläche (3×3, +20) → nicht gleich", () => {
    const flat = picture(W, H, () => 128);
    expect(compareRGBA(flat, dot(flat, W, 40, 30, 3, 20), W, H).verdict).not.toBe("same");
  });

  it("Unterschied ganz am rechten und unteren Rand wird gesehen", () => {
    expect(compareRGBA(a, dot(a, W, W - 2, H - 2, 2, 80), W, H).verdict).not.toBe("same");
  });

  /** Farbiges Bild: Rot, Grün und Blau mit eigenem Verlauf */
  const colored = (() => {
    const p = new Uint8ClampedArray(W * H * 4);
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        const i = (y * W + x) * 4;
        p[i] = 110 + ((x + 2 * y) % 40);
        p[i + 1] = 80 + ((2 * x + y) % 30);
        p[i + 2] = 60 + ((x + y) % 50);
        p[i + 3] = 255;
      }
    return p;
  })();

  it("Farbrauschen wie bei stark komprimierten Kopien (WhatsApp) → gleich", () => {
    // Farbe je 4×4-Block verschoben, Helligkeit bleibt: so rauscht die grob gespeicherte Farbe eines JPEG
    const sign: number[] = [];
    for (let i = 0; i < Math.ceil(W / 4) * Math.ceil(H / 4); i++) sign.push((Math.imul(i + 1, 2654435761) >>> 15) & 1 ? 1 : -1);
    const b = colored.slice();
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        const i = (y * W + x) * 4;
        const d = sign[(y >> 2) * Math.ceil(W / 4) + (x >> 2)];
        b[i] += 8 * d;
        b[i + 1] -= 4 * d;
      }
    const r = compareRGBA(colored, b, W, H);
    expect(r.verdict).toBe("same");
    expect(r.k).toBeLessThan(0.5);
  });

  it("Stelle in anderer Farbe bei gleicher Helligkeit → nicht gleich", () => {
    const b = colored.slice();
    for (let y = 68; y < 72; y++)
      for (let x = 120; x < 124; x++) {
        const i = (y * W + x) * 4;
        b[i] += 40;
        b[i + 1] -= 20;
      }
    const r = compareRGBA(colored, b, W, H);
    expect(r.verdict).not.toBe("same");
    expect(r.kc).toBeGreaterThan(8);
    const [x, y] = r.spots[0];
    expect(Math.abs(x * W - 122)).toBeLessThan(5);
    expect(Math.abs(y * H - 70)).toBeLessThan(5);
  });

  it("über Vorschaubilder strenger", () => {
    const b = dot(a, W, 120, 70, 2, 24);
    const loose = new PixelCompare(W, H);
    loose.add(a, b, 0, H);
    const strict = new PixelCompare(W, H, SAME_K_THUMB);
    strict.add(a, b, 0, H);
    const k = loose.result().k;
    expect(k).toBeGreaterThan(SAME_K_THUMB);
    expect(k).toBeLessThan(2.6);
    expect(loose.result().verdict).toBe("same");
    expect(strict.result().verdict).toBe("unsure");
  });

  it("heller bearbeitet → verschieden", () => {
    const b = a.map((v, i) => (i % 4 === 3 ? v : v + 6));
    const r = compareRGBA(a, b, W, H);
    expect(r.verdict).toBe("different");
    expect(r.shift).toBeCloseTo(6, 0);
  });

  it("um einen Punkt verschoben → nicht gleich", () => {
    const sharp = picture(W, H, (x, y) => ((x >> 2) + (y >> 2)) % 2 ? 40 : 210);
    const moved = picture(W, H, (x, y) => (((x + 1) >> 2) + (y >> 2)) % 2 ? 40 : 210);
    expect(compareRGBA(sharp, moved, W, H).verdict).not.toBe("same");
  });

  it("streifenweise = alles auf einmal", () => {
    const h = 600;
    const big = picture(64, h);
    const b = dot(big, 64, 30, 517, 3, 50);
    const whole = compareRGBA(big, b, 64, h);
    const c = new PixelCompare(64, h);
    for (const [y0, y1] of stripes(h, 256)) c.add(big.subarray(y0 * 64 * 4, y1 * 64 * 4), b.subarray(y0 * 64 * 4, y1 * 64 * 4), y0, y1);
    expect(c.result()).toEqual(whole);
  });

  it("Streifen decken jede Zeile ab und sind mindestens 8 hoch", () => {
    for (const h of [8, 9, 255, 256, 257, 263, 264, 600, 3024]) {
      const s = stripes(h, 256);
      expect(s[0][0]).toBe(0);
      expect(s[s.length - 1][1]).toBe(h);
      for (let i = 1; i < s.length; i++) expect(s[i][0]).toBe(s[i - 1][1]);
      for (const [y0, y1] of s) expect(y1 - y0).toBeGreaterThanOrEqual(8);
    }
  });

  it("Urteil: nicht messbar → nicht sicher", () => {
    expect(judge(NaN, 1, 0)).toBe("unsure");
    expect(judge(1, 1, 0.2)).toBe("same");
    expect(judge(5, 1, 0.2)).toBe("unsure");
    expect(judge(30, 1, 0.2)).toBe("different");
    expect(judge(1, 1, 2)).toBe("unsure");
    expect(judge(1, 1, 4)).toBe("different");
    expect(judge(1, 1, 0.2, 9)).toBe("unsure"); // Farbe zu weit weg
    expect(judge(2.3, 1, 0.2)).toBe("same");
    expect(judge(2.3, 1, 0.2, 0, SAME_K_THUMB)).toBe("unsure");
  });

  it("Grösse und Seitenverhältnis", () => {
    expect(sameAspect(4032, 3024, 2016, 1512)).toBe(true);
    expect(sameAspect(4032, 3024, 3024, 3024)).toBe(false);
    expect(compareSize(4032, 3024, 2016, 1512, 4096)).toEqual([2016, 1512]);
    expect(compareSize(8064, 6048, 8064, 6048, 4096)).toEqual([4096, 3072]);
  });
});

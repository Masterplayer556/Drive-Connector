/// <reference types="node" />
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { dayKey, isLight, readPrefs, rollIfNewDay, rollThemes, THEMES, type ThemePrefs } from "./theme";

// Vitest lädt CSS-Dateien als leeren Text → direkt von der Platte lesen
const readCss = (name: string) => readFileSync(new URL(`../${name}`, import.meta.url), "utf8");

describe("Designs", () => {
  it("jede Kennung nur einmal", () => {
    expect(new Set(THEMES.map((t) => t.id)).size).toBe(THEMES.length);
  });
  it("Gegenstück für Automatisch hell/dunkel: gibt es und ist das Gegenteil (hell ↔ dunkel)", () => {
    for (const t of THEMES) {
      const pair = THEMES.find((x) => x.id === t.pair);
      expect(pair, `${t.id} → ${t.pair}`).toBeDefined();
      expect(pair!.light, `${t.id} → ${t.pair}`).toBe(!t.light);
    }
  });
  it("jedes Design hat seine Farben im CSS, helle Designs mit color-scheme: light", () => {
    const css = readCss("styles.css") + readCss("designs.css") + readCss("designs-neu.css");
    for (const t of THEMES) {
      const block = css.match(new RegExp(`:root\\[data-theme="${t.id}"\\] \\{([^}]*)\\}`));
      expect(block, t.id).not.toBeNull();
      expect(block![1].includes("color-scheme: light"), t.id).toBe(t.light);
    }
  });
});

describe("Ersetzte Designs", () => {
  it("Jahreszeit und Jahreszeiten werden zu Herbst, Tinte zu Kintsugi", () => {
    const store = new Map<string, string>();
    const prev = globalThis.localStorage;
    globalThis.localStorage = {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => void store.set(k, v),
      removeItem: (k: string) => void store.delete(k),
    } as Storage;
    try {
      store.set(
        "drivepool.theme",
        JSON.stringify({ theme: "jahreszeit", auto: true, light: "jahreszeiten", dark: "tinte", daily: false, day: "" }),
      );
      expect(readPrefs()).toMatchObject({ theme: "herbst", light: "herbst", dark: "kintsugi" });
    } finally {
      globalThis.localStorage = prev;
    }
  });
});

const base: ThemePrefs = { theme: "aurora", auto: false, light: "polar", dark: "aurora", daily: true, day: "2026-11-15" };
/** Feste „Zufalls“-Folge für die Tests */
const seq = (...values: number[]) => {
  let i = 0;
  return () => values[i++ % values.length];
};

describe("Design würfeln", () => {
  it("ohne Automatik: irgendein anderes Design", () => {
    for (const r of [0, 0.3, 0.6, 0.999]) {
      const next = rollThemes(base, () => r);
      expect(next.theme).not.toBe("aurora");
      expect(THEMES.some((t) => t.id === next.theme)).toBe(true);
      expect([next.light, next.dark]).toEqual(["polar", "aurora"]);
    }
  });
  it("mit Automatik: helles Design für hell, dunkles für dunkel – beide neu", () => {
    for (const r of [0, 0.5, 0.999]) {
      const next = rollThemes({ ...base, auto: true }, seq(r, 1 - r - 0.0005));
      expect(isLight(next.light)).toBe(true);
      expect(isLight(next.dark)).toBe(false);
      expect(next.light).not.toBe("polar");
      expect(next.dark).not.toBe("aurora");
      expect(next.theme).toBe("aurora");
    }
  });
  it("jeden Tag neu: nur an einem neuen Tag und nur wenn eingeschaltet", () => {
    expect(rollIfNewDay(base, "2026-11-15")).toBe(base);
    expect(rollIfNewDay({ ...base, daily: false }, "2026-11-16")).toMatchObject({ theme: "aurora", day: "2026-11-15" });
    const next = rollIfNewDay(base, "2026-11-16", () => 0.4);
    expect(next.day).toBe("2026-11-16");
    expect(next.theme).not.toBe("aurora");
  });
  it("Tag in Ortszeit", () => {
    expect(dayKey(new Date(2026, 0, 5, 23, 59))).toBe("2026-01-05");
  });
});

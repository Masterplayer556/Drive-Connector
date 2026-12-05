import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { parseWeather, storedWeather, weatherKind } from "./weather";

describe("Live-Wetter", () => {
  it("WMO-Code → Wetter", () => {
    expect(weatherKind(0)).toBe("klar");
    expect(weatherKind(2)).toBe("wolkig");
    expect(weatherKind(3)).toBe("bedeckt");
    expect(weatherKind(45)).toBe("nebel");
    expect(weatherKind(53)).toBe("regen");
    expect(weatherKind(66)).toBe("regen");
    expect(weatherKind(81)).toBe("regen");
    expect(weatherKind(73)).toBe("schnee");
    expect(weatherKind(86)).toBe("schnee");
    expect(weatherKind(95)).toBe("gewitter");
  });

  it("Antwort von Open-Meteo lesen", () => {
    expect(
      parseWeather(
        {
          current: {
            weather_code: 71,
            temperature_2m: -1.6,
            wind_speed_10m: 34.4,
          },
        },
        1000,
      ),
    ).toEqual({ kind: "schnee", temp: -2, wind: 34, at: 1000 });
  });

  it("unbrauchbare Antwort → nichts", () => {
    expect(parseWeather(null)).toBeNull();
    expect(parseWeather({})).toBeNull();
    expect(parseWeather({ current: { temperature_2m: 4 } })).toBeNull();
  });

  describe("gespeichertes Wetter", () => {
    const store = new Map<string, string>();
    beforeEach(() => {
      store.clear();
      vi.stubGlobal("localStorage", {
        getItem: (k: string) => store.get(k) ?? null,
        setItem: (k: string, v: string) => void store.set(k, v),
        removeItem: (k: string) => void store.delete(k),
      });
    });
    afterEach(() => vi.unstubAllGlobals());

    it("nur wenn eingeschaltet und frisch", () => {
      const w = { kind: "regen", temp: 8, wind: 12, at: 1_000_000 };
      store.set("drivepool.weather.data", JSON.stringify(w));
      expect(storedWeather(1_000_000)).toBeNull();
      store.set("drivepool.weather", "1");
      expect(storedWeather(1_000_000 + 60_000)).toEqual(w);
      expect(storedWeather(1_000_000 + 4 * 60 * 60_000)).toBeNull();
    });

    it("alte Daten ohne Wind und Unsinn", () => {
      store.set("drivepool.weather", "1");
      store.set(
        "drivepool.weather.data",
        JSON.stringify({ kind: "nebel", sun: [8, 16], temp: 3, at: 5 }),
      );
      expect(storedWeather(10)).toEqual({
        kind: "nebel",
        temp: 3,
        wind: 0,
        at: 5,
      });
      store.set("drivepool.weather.data", JSON.stringify({ kind: "hagel", at: 5 }));
      expect(storedWeather(10)).toBeNull();
      store.set("drivepool.weather.data", "{kaputt");
      expect(storedWeather(10)).toBeNull();
    });
  });
});

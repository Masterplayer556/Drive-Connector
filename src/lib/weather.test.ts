import { describe, expect, it } from "vitest";
import { parseWeather, weatherKind } from "./weather";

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
    const w = parseWeather(
      {
        current: { weather_code: 71, temperature_2m: -1.6 },
        daily: { sunrise: ["2026-12-05T07:57"], sunset: ["2026-12-05T16:33"] },
      },
      1000,
    );
    expect(w).toEqual({
      kind: "schnee",
      sun: [7.95, 16.55],
      temp: -2,
      at: 1000,
    });
  });
  it("unbrauchbare Antwort → nichts", () => {
    expect(parseWeather(null)).toBeNull();
    expect(parseWeather({ current: { weather_code: 1 } })).toBeNull();
    expect(
      parseWeather({
        current: {},
        daily: { sunrise: ["2026-12-05T07:57"], sunset: ["2026-12-05T16:33"] },
      }),
    ).toBeNull();
  });
});

import { describe, expect, it } from "vitest";
import {
  daypartAt,
  easterSunday,
  firstAdvent,
  holidayAt,
  seasonState,
} from "./season";

const at = (y: number, m: number, d: number, h = 12) =>
  new Date(y, m - 1, d, h);

describe("Jahreszeit", () => {
  it("meteorologisch: Wechsel am 1. März, Juni, September, Dezember", () => {
    expect(seasonState(at(2026, 2, 28)).season).toBe("winter");
    expect(seasonState(at(2026, 3, 1)).season).toBe("fruehling");
    expect(seasonState(at(2026, 6, 1)).season).toBe("sommer");
    expect(seasonState(at(2026, 9, 1)).season).toBe("herbst");
    expect(seasonState(at(2026, 12, 1)).season).toBe("winter");
    expect(seasonState(at(2027, 1, 15)).season).toBe("winter");
  });
  it("fliessend: drei Wochen vorher kündigt sich die nächste an", () => {
    const mid = seasonState(at(2026, 10, 20));
    expect(mid.next).toBeNull();
    expect(mid.t).toBe(0);
    const late = seasonState(at(2026, 11, 25));
    expect(late).toMatchObject({ season: "herbst", next: "winter" });
    expect(late.t).toBeGreaterThan(0.6);
    expect(late.t).toBeLessThan(1);
    // Ende Februar: Schneeglöckchen – über den Jahreswechsel hinweg richtig
    expect(seasonState(at(2027, 2, 20))).toMatchObject({
      season: "winter",
      next: "fruehling",
    });
    expect(seasonState(at(2026, 12, 20)).next).toBeNull();
  });
  it("festgehalten: immer diese Jahreszeit, kein Übergang, nur passende Feiertage", () => {
    expect(seasonState(at(2026, 11, 25), "sommer")).toMatchObject({
      season: "sommer",
      next: null,
      t: 0,
    });
    expect(seasonState(at(2026, 12, 24), "sommer").holiday).toBeNull();
    expect(seasonState(at(2026, 12, 24), "winter").holiday).toBe("weihnachten");
  });
});

describe("Feiertage", () => {
  it("Ostern", () => {
    expect(easterSunday(2026)).toEqual(new Date(2026, 3, 5));
    expect(easterSunday(2027)).toEqual(new Date(2027, 2, 28));
    expect(easterSunday(2024)).toEqual(new Date(2024, 2, 31));
    expect(holidayAt(at(2026, 4, 3)).holiday).toBe("ostern");
    expect(holidayAt(at(2026, 4, 6)).holiday).toBe("ostern");
    expect(holidayAt(at(2026, 4, 7)).holiday).toBeNull();
  });
  it("Advent: Kerzen zählen jeden Sonntag eine dazu", () => {
    expect(firstAdvent(2026)).toEqual(new Date(2026, 10, 29));
    expect(firstAdvent(2022)).toEqual(new Date(2022, 10, 27));
    expect(holidayAt(at(2026, 11, 28)).holiday).toBeNull();
    expect(holidayAt(at(2026, 11, 29))).toEqual({
      holiday: "advent",
      advent: 1,
    });
    expect(holidayAt(at(2026, 12, 5))).toEqual({
      holiday: "advent",
      advent: 1,
    });
    expect(holidayAt(at(2026, 12, 6))).toEqual({
      holiday: "advent",
      advent: 2,
    });
    expect(holidayAt(at(2026, 12, 23))).toEqual({
      holiday: "advent",
      advent: 4,
    });
  });
  it("Weihnachten und Silvester", () => {
    expect(holidayAt(at(2026, 12, 24)).holiday).toBe("weihnachten");
    expect(holidayAt(at(2026, 12, 26)).holiday).toBe("weihnachten");
    expect(holidayAt(at(2026, 12, 27)).holiday).toBeNull();
    expect(holidayAt(at(2026, 12, 31)).holiday).toBe("silvester");
    expect(holidayAt(at(2027, 1, 1)).holiday).toBe("silvester");
    expect(holidayAt(at(2027, 1, 2)).holiday).toBeNull();
  });
});

describe("Tageszeit", () => {
  it("nach Sonnenauf- und -untergang des Monats", () => {
    expect(daypartAt(at(2026, 12, 5, 6))).toBe("nacht");
    expect(daypartAt(at(2026, 12, 5, 8))).toBe("morgen");
    expect(daypartAt(at(2026, 12, 5, 12))).toBe("tag");
    expect(daypartAt(at(2026, 12, 5, 16))).toBe("abend");
    expect(daypartAt(at(2026, 12, 5, 19))).toBe("nacht");
    expect(daypartAt(at(2026, 6, 20, 19))).toBe("tag");
    expect(daypartAt(at(2026, 6, 20, 21))).toBe("abend");
    expect(daypartAt(at(2026, 6, 20, 3))).toBe("nacht");
  });
  it("genaue Zeiten vom Standort haben Vorrang", () => {
    expect(daypartAt(at(2026, 12, 5, 17), [8, 18])).toBe("abend");
    expect(daypartAt(at(2026, 12, 5, 15), [8, 18])).toBe("tag");
  });
});

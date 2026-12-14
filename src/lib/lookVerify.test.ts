import { describe, expect, it } from "vitest";
import { applyPixel, pairKey, pixelTodo, quickVerdict, reps, type PairCheck } from "./lookVerify";
import type { Item } from "./types";

const item = (id: string, md5: string, extra: Partial<Item> = {}): Item => ({
  account_id: "a",
  drive_id: id,
  name: `${id}.jpg`,
  is_folder: false,
  mime_type: "image/jpeg",
  parent_drive_id: null,
  size: 1,
  md5,
  taken_at: null,
  description: null,
  path: `A/${id}.jpg`,
  parent_key: "a",
  ...extra,
});

describe("Bildpunkt-Prüfung von Gruppen", () => {
  // 1 ist das beste (höchste Auflösung) → Vergleichsbild
  const g = [
    item("1", "m1", { width: 4000, height: 3000 }),
    item("2", "m2", { width: 2000, height: 1500 }),
    item("3", "m3", { width: 1000, height: 750 }),
  ];

  it("Vergleichsbild ist das beste, ein Foto pro Prüfsumme", () => {
    const dup = item("1b", "m1", { width: 4000, height: 3000 });
    expect(reps([g[2], dup, g[1], g[0]]).map((i) => i.md5)).toEqual(["m1", "m2", "m3"]);
  });

  it("ohne Urteil: alles „wird geprüft“, nichts verschwindet", () => {
    expect(pixelTodo([g], new Map()).map((p) => p.key)).toEqual([pairKey("m1", "m2"), pairKey("m1", "m3")]);
    expect(applyPixel([g], new Map())).toEqual([{ items: g, status: { m1: "ref", m2: "pending", m3: "pending" } }]);
  });

  it("gleich / nicht sicher / verschieden", () => {
    const cache = new Map<string, PairCheck>([
      [pairKey("m1", "m2"), { v: "same" }],
      [pairKey("m3", "m1"), { v: "unsure", p: [[0.5, 0.5]] }],
    ]);
    expect(pixelTodo([g], cache)).toEqual([]);
    expect(applyPixel([g], cache)).toEqual([{ items: g, status: { m1: "ref", m2: "same", m3: "unsure" } }]);
    cache.set(pairKey("m1", "m3"), { v: "different" });
    expect(applyPixel([g], cache)).toEqual([{ items: [g[0], g[1]], status: { m1: "ref", m2: "same" } }]);
  });

  it("alle verschieden → keine Gruppe mehr", () => {
    const cache = new Map<string, PairCheck>([
      [pairKey("m1", "m2"), { v: "different" }],
      [pairKey("m1", "m3"), { v: "different" }],
    ]);
    // m2 und m3 werden noch untereinander verglichen (bis dahin: „wird geprüft“)
    expect(pixelTodo([g], cache).map((p) => p.key)).toEqual([pairKey("m2", "m3")]);
    expect(applyPixel([g], cache)).toEqual([{ items: [g[1], g[2]], status: { m2: "ref", m3: "pending" } }]);
    cache.set(pairKey("m2", "m3"), { v: "different" });
    expect(pixelTodo([g], cache)).toEqual([]);
    expect(applyPixel([g], cache)).toEqual([]);
  });

  it("bestes Foto ist eine bearbeitete Fassung → die anderen bilden ihre eigene Gruppe", () => {
    const cache = new Map<string, PairCheck>([
      [pairKey("m1", "m2"), { v: "different" }],
      [pairKey("m1", "m3"), { v: "different" }],
      [pairKey("m2", "m3"), { v: "same" }],
    ]);
    expect(applyPixel([g], cache)).toEqual([{ items: [g[1], g[2]], status: { m2: "ref", m3: "same" } }]);
  });

  it("verschiedene Aufnahmezeit → verschieden, ohne zu laden", () => {
    expect(quickVerdict({ taken_at: "2024-05-01T10:00:00Z" }, { taken_at: "2024-05-01T10:00:01Z" })).toBe("different");
    expect(quickVerdict({ taken_at: "2024-05-01T10:00:00Z" }, { taken_at: "2024-05-01T10:00:00Z" })).toBeNull();
    expect(quickVerdict({ taken_at: "2024-05-01T10:00:00Z" }, { taken_at: null })).toBeNull();
    const burst = [item("1", "m1", { taken_at: "2024-05-01T10:00:00Z" }), item("2", "m2", { taken_at: "2024-05-01T10:00:02Z" })];
    expect(pixelTodo([burst], new Map())).toEqual([]);
    expect(applyPixel([burst], new Map())).toEqual([]);
  });

  it("gleiches Paar in zwei Gruppen wird nur einmal geprüft", () => {
    const h = [g[0], g[1]];
    expect(pixelTodo([g, h], new Map()).length).toBe(2);
  });
});

import { describe, expect, it } from "vitest";
import { inFolder, inRange, parseQuery, parseWhen } from "./query";

describe("KI-Suche: Filter im Suchtext", () => {
  it("O: Ordner", () => {
    expect(parseQuery("O: Ferien Strand")).toEqual({ text: "Strand", folder: "Ferien", video: false, tag: null, when: null });
    expect(parseQuery("Hund o:Mathe")).toEqual({ text: "Hund", folder: "Mathe", video: false, tag: null, when: null });
    expect(parseQuery('O: "Ferien 2024" Strand')).toEqual({ text: "Strand", folder: "Ferien 2024", video: false, tag: null, when: null });
    expect(parseQuery("Ordner: Schule Tafel")).toEqual({ text: "Tafel", folder: "Schule", video: false, tag: null, when: null });
    expect(parseQuery("O: Ferien")).toEqual({ text: "", folder: "Ferien", video: false, tag: null, when: null });
  });
  it("Ohne Filter bleibt alles", () => {
    expect(parseQuery("Hund im Schnee")).toEqual({ text: "Hund im Schnee", folder: null, video: false, tag: null, when: null });
    expect(parseQuery("Zoo: Löwe")).toEqual({ text: "Zoo: Löwe", folder: null, video: false, tag: null, when: null });
  });
  it("Video", () => {
    expect(parseQuery("Video Strand")).toEqual({ text: "Strand", folder: null, video: true, tag: null, when: null });
    expect(parseQuery("Videos vom Geburtstag")).toEqual({ text: "Geburtstag", folder: null, video: true, tag: null, when: null });
    expect(parseQuery("Videos")).toEqual({ text: "", folder: null, video: true, tag: null, when: null });
    expect(parseQuery("O: Ferien Video")).toEqual({ text: "", folder: "Ferien", video: true, tag: null, when: null });
  });
  it("#Tag", () => {
    expect(parseQuery("#Ferien Strand")).toEqual({ text: "Strand", folder: null, video: false, tag: "Ferien", when: null });
    expect(parseQuery('Hund #"Ferien 2024"')).toEqual({ text: "Hund", folder: null, video: false, tag: "Ferien 2024", when: null });
    expect(parseQuery("#Rot")).toEqual({ text: "", folder: null, video: false, tag: "Rot", when: null });
  });
  it("Ordner passt", () => {
    expect(inFolder("Privat/Ferien 2024/Italien/IMG_1.jpg", "ferien")).toBe(true);
    expect(inFolder("Privat/Ferien 2024/Italien/IMG_1.jpg", "Italien")).toBe(true);
    expect(inFolder("Privat/Ferien 2024/Italien/IMG_1.jpg", "ferien 2024/italien")).toBe(true);
    expect(inFolder("Archiv/Mathe/IMG_1.jpg", "Ferien")).toBe(false);
    expect(inFolder("Ferien.jpg", "Ferien")).toBe(false); // Dateiname zählt nicht
  });
});

describe("Zeitfilter im Suchtext", () => {
  const now = new Date(2026, 11, 14, 15, 0); // Mo 14.12.2026
  const d = (y: number, m: number, day: number) => new Date(y, m, day).getTime();
  it("erkennt relative Angaben und lässt den Rest stehen", () => {
    expect(parseWhen("Tafel Mathe gestern", now)).toEqual({ rest: "Tafel Mathe", when: { from: d(2026, 11, 13), to: d(2026, 11, 14), label: "gestern" } });
    const w = parseWhen("letzte Woche", now).when!;
    expect([w.from, w.to]).toEqual([d(2026, 11, 7), d(2026, 11, 14)]);
    expect(parseWhen("diesen Monat", now).when!.from).toBe(d(2026, 11, 1));
  });
  it("Monat ohne Jahr ist der letzte, der schon begonnen hat", () => {
    expect(parseWhen("Ski März", now).when!.label).toBe("März 2026");
    expect(parseWhen("Ski März 2025", now).when!.from).toBe(d(2025, 2, 1));
  });
  it("Jahr, Datum und Bereich", () => {
    expect(parseWhen("Ferien 2024", now)).toMatchObject({ rest: "Ferien", when: { from: d(2024, 0, 1), to: d(2025, 0, 1) } });
    expect(parseWhen("3.2.2025", now).when).toMatchObject({ from: d(2025, 1, 3), to: d(2025, 1, 4) });
    expect(parseWhen("Z: 3.2.–10.2. Tafel", now)).toMatchObject({ rest: "Tafel", when: { from: d(2026, 1, 3), to: d(2026, 1, 11) } });
  });
  it("ohne Zeitangabe bleibt alles", () => {
    expect(parseWhen("IMG_2024_05.jpg Strand", now)).toEqual({ rest: "IMG_2024_05.jpg Strand", when: null });
    expect(parseQuery("O: Ferien Video gestern", now)).toMatchObject({ folder: "Ferien", video: true, when: { label: "gestern" } });
  });
  it("inRange nimmt Aufnahme-, sonst Hochladedatum", () => {
    const r = { from: d(2026, 11, 13), to: d(2026, 11, 14), label: "" };
    expect(inRange({ taken_at: new Date(2026, 11, 13, 10).toISOString() }, r)).toBe(true);
    expect(inRange({ taken_at: null, created_time: new Date(2026, 11, 13, 10).toISOString() }, r)).toBe(true);
    expect(inRange({ taken_at: new Date(2026, 0, 1).toISOString(), created_time: new Date(2026, 11, 13).toISOString() }, r)).toBe(false);
  });
});

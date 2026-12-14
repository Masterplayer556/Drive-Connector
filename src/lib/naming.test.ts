import { describe, expect, it } from "vitest";
import { childKey, maxNumber, naturalCompare, protectedName, pureNumber, splitExt, validFolderName, withOriginalName } from "./naming";

describe("naturalCompare", () => {
  it("sortiert Zahlen natürlich", () => {
    const names = ["10.png", "2.png", "1.png", "0080.png", "81.png", "IMG_1.jpg", "Foto_2026.png"];
    expect([...names].sort(naturalCompare)).toEqual([
      "1.png",
      "2.png",
      "10.png",
      "0080.png",
      "81.png",
      "Foto_2026.png",
      "IMG_1.jpg",
    ]);
  });
});

describe("splitExt / pureNumber", () => {
  it("trennt die Endung", () => {
    expect(splitExt("a.b.png")).toEqual({ base: "a.b", ext: ".png" });
    expect(splitExt("ohne")).toEqual({ base: "ohne", ext: "" });
    expect(splitExt(".png")).toEqual({ base: ".png", ext: "" });
  });
  it("erkennt reine Zahlen", () => {
    expect(pureNumber("0080.png")).toBe(80);
    expect(pureNumber("5")).toBe(5);
    expect(pureNumber("1a.png")).toBeNull();
    expect(pureNumber("IMG_0001.png")).toBeNull();
    expect(pureNumber("1.2.png")).toBeNull();
  });
  it("findet die höchste Zahl", () => {
    expect(maxNumber(["1.png", "0080.png", "IMG_99.png", "3.jpg"])).toBe(80);
    expect(maxNumber(["IMG_1.png"])).toBe(0);
  });
});

describe("protectedName", () => {
  const now = new Date(2026, 10, 2, 14, 32, 5);
  it("baut Foto_Datum-Namen und behält die Endung", () => {
    expect(protectedName("0001.png", now, new Set())).toBe("Foto_2026-11-02_14-32-05.png");
  });
  it("zählt bei Gleichstand hoch", () => {
    const taken = new Set(["foto_2026-11-02_14-32-05.png", "foto_2026-11-02_14-32-05_2.png"]);
    expect(protectedName("7.png", now, taken)).toBe("Foto_2026-11-02_14-32-05_3.png");
  });
});

describe("Ordner", () => {
  it("baut Schlüssel in Kleinbuchstaben", () => {
    expect(childKey("", "Schule")).toBe("schule");
    expect(childKey("schule", "Mathe")).toBe("schule/mathe");
  });
  it("prüft Ordnernamen", () => {
    expect(validFolderName("  ")).not.toBeNull();
    expect(validFolderName("a/b")).not.toBeNull();
    expect(validFolderName("Mathe")).toBeNull();
  });
});

describe("withOriginalName", () => {
  it("ohne Beschreibung → Originalname", () => {
    expect(withOriginalName(null, "IMG_1.jpg")).toBe("Originalname: IMG_1.jpg");
  });
  it("eigene Beschreibung bleibt, Zeile kommt dazu", () => {
    expect(withOriginalName("Ferien am See", "IMG_1.jpg")).toBe("Ferien am See\nOriginalname: IMG_1.jpg");
  });
  it("vorhandener Originalname bleibt (zweites Umbenennen)", () => {
    expect(withOriginalName("Notiz\nOriginalname: IMG_1.jpg", "3.jpg")).toBe("Notiz\nOriginalname: IMG_1.jpg");
  });
});

describe("Zeitstempel sind keine Aufzählung", () => {
  it("13-stellige Namen (Downloads) zählen nicht als reine Zahl", () => {
    expect(pureNumber("1701432000000.jpg")).toBeNull();
    expect(maxNumber(["1.jpg", "2.jpg", "1701432000000.jpg"])).toBe(2);
    expect(pureNumber("123456789.jpg")).toBe(123456789);
  });
});

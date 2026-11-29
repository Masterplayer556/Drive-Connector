import { describe, expect, it } from "vitest";
import { findInTheWay, guardFolder, isInTheWay, isNumberName, numberRange, outOfTheWayName } from "./aufzaehlung";
import { naturalCompare } from "./naming";

const files = (...names: string[]) => names.map((name, i) => ({ id: String(i), name }));

describe("Aufzählungs-Schutz (Regel 16)", () => {
  it("erkennt reine Zahlen wie der Zahlen-Schutz", () => {
    expect(["1.png", "0080.jpg", "12", "5.HEIC"].map(isNumberName)).toEqual([true, true, true, true]);
    expect(["12.5.png", "12a.png", "IMG_1.png", ".5", "12 (1).png", "Foto_1.png"].map(isNumberName)).toEqual([
      false, false, false, false, false, false,
    ]);
  });

  it("Bereich = erste und letzte Zahl in Ordner-Reihenfolge (nicht alphabetisch)", () => {
    expect(numberRange(["10.png", "2.png", "IMG.png", "0080.png"])).toEqual({ lo: "2.png", hi: "0080.png" });
    expect(numberRange(["a.png", "b.png"])).toBeNull();
  });

  it("findet Fotos zwischen den Nummern – auch solche, die mit einer Zahl beginnen", () => {
    const range = numberRange(["1.png", "50.png"]);
    for (const n of ["12_Tafel.png", "12 (1).png", "12.5.png", "3a.jpg", "9MDID_JJD.png"]) expect(isInTheWay(n, range)).toBe(true);
    // hinter allen Zahlen, vor allen Zahlen oder selbst eine Zahl → in Ordnung
    for (const n of ["IMG_4821.jpg", "Foto_3.png", "50a.png", "2024-05-01 Tafel.png", "_Titel.png", "7.png"]) {
      expect(isInTheWay(n, range)).toBe(false);
    }
  });

  it("ohne oder mit nur einer Zahl gibt es nichts dazwischen", () => {
    expect(isInTheWay("1a.png", null)).toBe(false);
    expect(guardFolder(files("1.png", "1a.png", "IMG.png"))).toEqual([]);
  });

  it("prüft einen ganzen Ordner und vergibt eindeutige Namen", () => {
    const r = guardFolder(files("1.png", "2.png", "10.png", "2a.png", "Foto_2a.png", "9 Kopie.jpg", "Urlaub.png"));
    expect(r.map((x) => [x.from, x.to])).toEqual([
      ["2a.png", "Foto_2a_2.png"],
      ["9 Kopie.jpg", "Foto_9 Kopie.jpg"],
    ]);
  });

  it("nach dem Umbenennen steht nichts mehr zwischen den Nummern", () => {
    const names = ["1.png", "2.png", "3.png", "10.png", "2 (1).png", "3_alt.png", "½.png", "IMG_1.png"];
    const renamed = new Map(guardFolder(files(...names)).map((x) => [x.from, x.to]));
    const after = names.map((n) => renamed.get(n) ?? n).sort(naturalCompare);
    expect(after.slice(0, 4)).toEqual(["1.png", "2.png", "3.png", "10.png"]);
    expect(guardFolder(files(...after))).toEqual([]);
  });

  it("Gross-/Kleinschreibung zählt beim Belegt-Prüfen nicht", () => {
    const taken = new Set(["foto_3a.png"]);
    expect(outOfTheWayName("3a.png", taken)).toBe("Foto_3a_2.png");
    expect(taken.has("foto_3a_2.png")).toBe(true);
  });

  it("gruppiert alle Konten-Hälften eines Ordners zusammen", () => {
    const row = (account_id: string, parent_key: string, name: string) => ({
      account_id, drive_id: `${account_id}-${name}`, name, description: null, parent_key, path: `Archiv/${parent_key}/${name}`,
    });
    const r = findInTheWay([
      row("A", "mathe", "1.png"),
      row("B", "mathe", "40.png"), // zweite Hälfte im anderen Konto
      row("B", "mathe", "17_Tafel.png"),
      row("A", "deutsch", "Blatt.png"),
      row("A", "deutsch", "3a.png"), // keine Zahlen im Ordner → kein Befund
    ]);
    expect(r).toHaveLength(1);
    expect(r[0]).toMatchObject({ key: "mathe", path: "Archiv/mathe" });
    expect(r[0].renames.map((x) => [x.file.account_id, x.to])).toEqual([["B", "Foto_17_Tafel.png"]]);
  });
});

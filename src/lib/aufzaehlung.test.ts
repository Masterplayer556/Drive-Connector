import { describe, expect, it } from "vitest";
import { findInTheWay, guardFolder, isInTheWay, isSequenceName, numberRange, outOfTheWayName } from "./aufzaehlung";
import { naturalCompare } from "./naming";

const files = (...names: string[]) => names.map((name, i) => ({ id: String(i), name }));

describe("Aufzählungs-Schutz (Regel 16)", () => {
  it("Glieder der Aufzählung: Zahlen und Zahlen mit Buchstaben, jede Endung", () => {
    expect(["1.png", "0080.jpg", "12", "5.HEIC", "1a", "3b.PNG", "4E.jpg", "12ab.jpeg"].map(isSequenceName)).toEqual([
      true, true, true, true, true, true, true, true,
    ]);
    expect(
      ["12.5.png", "12abc.png", "12a1.png", "IMG_0008.png", ".5", "12 (1).png", "Foto_1.png", "1d25cf915fa3b075.PNG", "4ECB9A3D-3282.jpeg"].map(
        isSequenceName,
      ),
    ).toEqual([false, false, false, false, false, false, false, false, false]);
  });

  it("Bereich = erste und letzte Zahl in Ordner-Reihenfolge (nicht alphabetisch)", () => {
    expect(numberRange(["10.png", "2.png", "IMG.png", "0080.png"])).toEqual({ lo: "2.png", hi: "0080.png" });
    expect(numberRange(["a.png", "b.png"])).toBeNull();
  });

  it("findet Fotos zwischen den Nummern – auch solche, die mit einer Zahl beginnen", () => {
    const range = numberRange(["1.png", "50.png"]);
    for (const n of ["12_Tafel.png", "12 (1).png", "12.5.png", "3a1.jpg", "9MDID_JJD.png", "1d25cf915fa3b075.PNG", "4ECB9A3D-3282.jpeg"]) {
      expect(isInTheWay(n, range)).toBe(true);
    }
    // hinter allen Zahlen, vor allen Zahlen oder selbst eine Zahl → in Ordnung
    for (const n of ["IMG_4821.jpg", "IMG_0008.png", "Foto_3.png", "50a.png", "2024-05-01 Tafel.png", "_Titel.png", "7.png", "3a.jpg"]) {
      expect(isInTheWay(n, range)).toBe(false);
    }
  });

  it("ohne oder mit nur einer Zahl gibt es nichts dazwischen", () => {
    expect(isInTheWay("1a.png", null)).toBe(false);
    expect(guardFolder(files("1.png", "1_alt.png", "IMG.png"))).toEqual([]);
  });

  it("prüft einen ganzen Ordner und vergibt eindeutige Namen", () => {
    const r = guardFolder(files("1.png", "2.png", "10.png", "2_x.png", "Foto_2_x.png", "9 Kopie.jpg", "Urlaub.png"));
    expect(r.map((x) => [x.from, x.to])).toEqual([
      ["2_x.png", "Foto_2_x_2.png"],
      ["9 Kopie.jpg", "Foto_9 Kopie.jpg"],
    ]);
  });

  it("Videos stören die Aufzählung nicht (sie stehen immer ganz unten)", () => {
    // „4C8A….MOV“ läge dem Namen nach zwischen 3 und 5 – steht aber unten bei den Videos
    expect(guardFolder(files("1.jpg", "3.jpg", "5.jpg", "4C8A1F2E-77B1.MOV", "2_clip.mp4"))).toEqual([]);
    // nach Dateityp, auch ohne Video-Endung
    expect(guardFolder([{ name: "1.jpg" }, { name: "9.jpg" }, { name: "4_Film", mime_type: "video/quicktime" }])).toEqual([]);
    // ein Video mit Zahlen-Namen verlängert die Aufzählung der Fotos nicht
    expect(guardFolder(files("1.jpg", "5.jpg", "7_Tafel.jpg", "9.mov"))).toEqual([]);
    // Fotos dazwischen werden weiterhin gefunden
    expect(guardFolder(files("1.jpg", "5.jpg", "3_Tafel.jpg", "4.mov")).map((r) => r.from)).toEqual(["3_Tafel.jpg"]);
  });

  it("nach dem Umbenennen steht nichts mehr zwischen den Nummern", () => {
    const names = ["1.png", "2.png", "3.png", "10.png", "2 (1).png", "3_alt.png", "½.png", "IMG_1.png"];
    const renamed = new Map(guardFolder(files(...names)).map((x) => [x.from, x.to]));
    const after = names.map((n) => renamed.get(n) ?? n).sort(naturalCompare);
    expect(after.slice(0, 4)).toEqual(["1.png", "2.png", "3.png", "10.png"]);
    expect(guardFolder(files(...after))).toEqual([]);
  });

  it("Zahlen mit Buchstaben bleiben in der Aufzählung, alles andere dazwischen muss weg", () => {
    const r = guardFolder(files("1.png", "1a", "2.png", "3b.PNG", "4e.jpg", "5.png", "3d20766-8141.PNG", "IMG_0008.png", "2_Kopie.png"));
    expect(r.map((x) => x.from)).toEqual(["2_Kopie.png", "3d20766-8141.PNG"]);
  });

  it("ein Ordner nur mit Zahl+Buchstabe ist auch eine Aufzählung", () => {
    expect(guardFolder(files("1a.png", "1b.png", "1c_alt.png", "2a.png")).map((x) => x.from)).toEqual(["1c_alt.png"]);
  });

  it("Gross-/Kleinschreibung zählt beim Belegt-Prüfen nicht", () => {
    const taken = new Set(["foto_3_x.png"]);
    expect(outOfTheWayName("3_x.png", taken)).toBe("Foto_3_x_2.png");
    expect(taken.has("foto_3_x_2.png")).toBe(true);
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
      row("A", "deutsch", "3_alt.png"), // keine Zahlen im Ordner → kein Befund
    ]);
    expect(r).toHaveLength(1);
    expect(r[0]).toMatchObject({ key: "mathe", path: "Archiv/mathe" });
    expect(r[0].renames.map((x) => [x.file.account_id, x.to])).toEqual([["B", "Foto_17_Tafel.png"]]);
  });
});

describe("Zeitstempel-Namen", () => {
  it("gehören nicht zur Aufzählung", () => {
    expect(isSequenceName("1701432000000.jpg")).toBe(false);
    expect(isSequenceName("12a.jpg")).toBe(true);
    expect(numberRange(["1.jpg", "50.jpg", "1701432000000.jpg"])).toEqual({ lo: "1.jpg", hi: "50.jpg" });
  });
});

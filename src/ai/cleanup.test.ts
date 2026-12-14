import { describe, expect, it } from "vitest";
import { folderPrototypes, groupSuggestions, randomPhotos } from "./cleanup";
import type { Item } from "../lib/types";

const item = (path: string, id: string): Item => ({
  account_id: "a", drive_id: id, name: path.split("/").pop()!, is_folder: false, mime_type: "image/jpeg", parent_drive_id: null,
  size: 1, md5: id, taken_at: null, description: null, path, parent_key: path.split("/").slice(0, -1).join("/").toLowerCase(),
});
const v = (...xs: number[]) => new Float32Array(xs);

describe("Random aufräumen", () => {
  const items = new Map<string, Item>();
  const vectors = new Map<string, Float32Array>();
  const add = (path: string, id: string, vec?: Float32Array) => {
    items.set(`a/${id}`, item(path, id));
    if (vec) vectors.set(`a/${id}`, vec);
  };
  // Archiv/Mathe: Richtung x, Archiv/Ferien: Richtung y
  for (let i = 0; i < 3; i++) add(`Archiv/Mathe/m${i}.jpg`, `m${i}`, v(1, 0.05 * i, 0));
  for (let i = 0; i < 3; i++) add(`Archiv/Ferien/f${i}.jpg`, `f${i}`, v(0.05 * i, 1, 0));
  add("Archiv/Wenig/w.jpg", "w", v(0, 0, 1)); // zu wenig Fotos – kein Vorschlag
  add("Random/r1.jpg", "r1", v(0.9, 0.1, 0));
  add("Random/r2.jpg", "r2", v(0.95, 0, 0.1));
  add("Random/r3.jpg", "r3", v(0.1, 0.9, 0));
  add("Random/r4.jpg", "r4", v(0, 0, 1)); // passt nirgends
  add("Random/r5.jpg", "r5"); // nicht gelernt
  add("Random/Sub/s.jpg", "s", v(1, 0, 0)); // Unterordner von Random – nicht dabei
  add("Privat/Random/p.jpg", "p", v(1, 0, 0)); // Privat – nicht dabei

  it("nimmt nur gelernte Fotos direkt in Random (nicht Unterordner, nicht Privat)", () => {
    expect(randomPhotos(items, vectors).map(([, it]) => it.drive_id).sort()).toEqual(["r1", "r2", "r3", "r4"]);
  });

  it("schlägt nur Archiv-Ordner mit genug gelernten Fotos vor", () => {
    expect([...folderPrototypes(items, vectors).keys()].sort()).toEqual(["Archiv/Ferien", "Archiv/Mathe"]);
  });

  it("gruppiert nach bestem Ordner, ohne passenden Ordner zuletzt", () => {
    const groups = groupSuggestions(randomPhotos(items, vectors), vectors, folderPrototypes(items, vectors));
    expect(groups.map((g) => [g.path, g.items.map((i) => i.drive_id).sort()])).toEqual([
      ["Archiv/Mathe", ["r1", "r2"]],
      ["Archiv/Ferien", ["r3"]],
      [null, ["r4"]],
    ]);
  });
});

import { describe, expect, it } from "vitest";
import { orphanedUrls, photosOf } from "./offline";
import { offlineView } from "./offlineStore";
import type { Item } from "./types";

const item = (id: string, mime: string, account = "a"): Item => ({
  account_id: account, drive_id: id, name: id, is_folder: false, mime_type: mime, parent_drive_id: "p",
  size: 1, md5: null, taken_at: null, description: null, path: `X/${id}`, parent_key: "x",
});

describe("photosOf", () => {
  it("nimmt Fotos einmal, zählt Videos nur", () => {
    const r = photosOf([
      { folders: [], files: [item("1", "image/jpeg"), item("v", "video/mp4")] },
      { folders: [], files: [item("1", "image/jpeg"), item("2", "image/png"), item("d", "application/pdf")] },
    ]);
    expect(r.photos.map((p) => p.drive_id)).toEqual(["1", "2"]);
    expect(r.videos).toBe(1);
  });
});

describe("orphanedUrls", () => {
  it("behält Bilder, die ein anderer offline Ordner braucht", () => {
    expect(orphanedUrls(["a", "b", "c", "a"], [["b"], ["x", "c"]])).toEqual(["a"]);
    expect(orphanedUrls(["a"], [])).toEqual(["a"]);
  });
});

describe("offlineView", () => {
  const folder = (key: string) => ({ key, name: key.split("/").pop()!, path: key, parts: [] });
  const content = { folders: [folder("archiv/2024"), folder("archiv/2025")], files: [item("1", "image/jpeg")] };

  it("zeigt im gesicherten Ordner (und darunter) alles", () => {
    expect(offlineView("archiv/2024", content, ["archiv/2024"])).toBe(content);
    expect(offlineView("archiv/2024/mai", content, ["archiv/2024"])).toBe(content);
  });
  it("zeigt darüber nur den Weg zu gesicherten Ordnern, ohne Fotos", () => {
    const v = offlineView("archiv", content, ["archiv/2024/mai"]);
    expect(v.folders.map((f) => f.key)).toEqual(["archiv/2024"]);
    expect(v.files).toEqual([]);
    expect(offlineView("", { folders: [folder("archiv"), folder("privat")], files: [] }, ["archiv/2024"]).folders.map((f) => f.key)).toEqual([
      "archiv",
    ]);
  });
  it("ähnliche Namen zählen nicht als Weg", () => {
    expect(offlineView("", { folders: [folder("arch")], files: [] }, ["archiv"]).folders).toEqual([]);
  });
});

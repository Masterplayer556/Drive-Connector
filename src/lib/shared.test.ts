import { describe, expect, it } from "vitest";
import { FOLDER_MIME, type SharedFile } from "./google";
import { mergeShared, toSharedEntry } from "./shared";

const file = (id: string, extra: Partial<SharedFile> = {}): SharedFile => ({ id, name: `${id}.jpg`, mimeType: "image/jpeg", ...extra });

describe("mergeShared", () => {
  it("zeigt dieselbe Datei nur einmal, auch wenn sie für mehrere Konten freigegeben ist", () => {
    const r = mergeShared(
      [
        { accountId: "a", files: [file("x")] },
        { accountId: "b", files: [file("x"), file("y")] },
      ],
      [],
    );
    expect(r.files.map((e) => [e.item.account_id, e.item.drive_id])).toEqual(
      expect.arrayContaining([
        ["a", "x"],
        ["b", "y"],
      ]),
    );
    expect(r.files).toHaveLength(2);
  });

  it("lässt oben eigene Dateien weg (die sind schon im Pool), in einem Ordner aber nicht", () => {
    const mine = file("m", { owners: [{ emailAddress: "Ich@Gmail.com" }] });
    const foreign = file("f", { owners: [{ emailAddress: "anna@gmail.com" }] });
    expect(mergeShared([{ accountId: "a", files: [mine, foreign] }], ["ich@gmail.com"]).files.map((e) => e.item.drive_id)).toEqual(["f"]);
    expect(mergeShared([{ accountId: "a", files: [mine, foreign] }], ["ich@gmail.com"], "ordner").files).toHaveLength(2);
  });

  it("trennt Ordner und Fotos; Ordner nach Name, Fotos neueste zuerst", () => {
    const r = mergeShared(
      [
        {
          accountId: "a",
          files: [
            file("alt", { imageMediaMetadata: { time: "2020:01:01 10:00:00" } }),
            { id: "o2", name: "Ferien 10", mimeType: FOLDER_MIME },
            file("neu", { sharedWithMeTime: "2026-12-01T10:00:00Z" }),
            { id: "o1", name: "Ferien 9", mimeType: FOLDER_MIME },
          ],
        },
      ],
      [],
    );
    expect(r.folders.map((e) => e.item.name)).toEqual(["Ferien 9", "Ferien 10"]);
    expect(r.files.map((e) => e.item.drive_id)).toEqual(["neu", "alt"]);
  });
});

describe("toSharedEntry", () => {
  it("übernimmt Aufnahmezeit, gedrehte Masse und wer freigegeben hat", () => {
    const e = toSharedEntry(
      file("x", {
        size: "1234",
        imageMediaMetadata: { time: "2024:05:01 14:22:11", width: 4000, height: 3000, rotation: 1 },
        sharingUser: { displayName: "Anna", emailAddress: "anna@gmail.com" },
      }),
      "a",
      "p",
    );
    expect(e.item).toMatchObject({ account_id: "a", drive_id: "x", parent_drive_id: "p", size: 1234, taken_at: "2024-05-01T14:22:11Z", width: 3000, height: 4000 });
    expect(e.from).toBe("Anna");
  });
});

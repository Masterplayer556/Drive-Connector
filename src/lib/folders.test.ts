import { beforeEach, describe, expect, it, vi } from "vitest";

const calls: string[] = [];
let failOn = "";
let syncFails = false;
let inDrive: string[] = [];

vi.mock("./google", () => ({
  FOLDER_MIME: "application/vnd.google-apps.folder",
  createFolder: vi.fn(async (a: string, name: string) => {
    calls.push(`create ${a}/${name}`);
    return { id: "new-" + name };
  }),
  queryIds: vi.fn(async () => inDrive),
  moveWithin: vi.fn(async (a: string, id: string) => {
    calls.push(`move ${a}/${id}`);
    if (id === failOn) throw new Error("Google (403): userRateLimitExceeded");
    return { id };
  }),
  trashItem: vi.fn(async (a: string, id: string) => {
    calls.push(`trash ${a}/${id}`);
    if (id === failOn) throw new Error("Google (500)");
    return { id };
  }),
  updateItem: vi.fn(async (a: string, id: string) => {
    calls.push(`rename ${a}/${id}`);
    if (id === failOn) throw new Error("Google (500)");
    return { id };
  }),
}));
vi.mock("./supabase", () => ({
  supabase: { from: () => ({ select: async () => ({ data: [] }), delete: () => ({ eq: async () => ({}) }), upsert: async () => ({}) }) },
}));
vi.mock("./folderColors", () => ({
  customHue: () => 1,
  moveFolderHues: async () => undefined,
  setFolderHue: async () => undefined,
}));
let partsInIndex = true;
vi.mock("./db", () => ({
  fetchFolderParts: async (path: string) =>
    path === "Ferien/Rom"
      ? [
          { account_id: "A", drive_id: "fA", parent_drive_id: "pA" },
          { account_id: "B", drive_id: "fB", parent_drive_id: "pB" },
          { account_id: "C", drive_id: "fC", parent_drive_id: "pC" },
        ]
      : [],
  findFolderInAccount: async (a: string) => (partsInIndex ? { drive_id: "target-" + a } : null),
  syncAccounts: vi.fn(async () => {
    calls.push("sync");
    if (syncFails) throw new Error("Failed to send a request to the Edge Function");
    return [];
  }),
  writeLog: async () => undefined,
  writeLogs: async () => undefined,
}));

const { moveLogicalFolder, PartialFolderError, PathResolver, renameLogicalFolder, trashLogicalFolder } = await import("./folders");

const accounts = ["A", "B", "C"].map((id) => ({ id, root_folder_id: "root-" + id, status: "active", role: "schule" })) as never[];
const folder = { key: "ferien/rom", name: "Rom", path: "Ferien/Rom", parts: [] };
const target = { key: "archiv", name: "Archiv", path: "Archiv" };

beforeEach(() => {
  calls.length = 0;
  failOn = "";
  syncFails = false;
  partsInIndex = true;
  inDrive = [];
});

describe("Ordner in mehreren Konten: ein Teil scheitert", () => {
  it("Verschieben: die übrigen Teile laufen weiter, Abgleich und Rückgängig für das Verschobene", async () => {
    failOn = "fB";
    const err = await moveLogicalFolder(folder, target, accounts).catch((e: unknown) => e);
    expect(err).toBeInstanceOf(PartialFolderError);
    expect((err as InstanceType<typeof PartialFolderError>).change.parts.map((p) => p.drive_id)).toEqual(["fA", "fC"]);
    expect(String((err as Error).message)).toMatch(/2 von 3/);
    expect(calls).toContain("sync");
  });

  it("Umbenennen: die übrigen Teile laufen weiter, Rückgängig nur für die umbenannten", async () => {
    failOn = "fB";
    const err = await renameLogicalFolder(folder, "Rom2").catch((e: unknown) => e);
    expect(err).toBeInstanceOf(PartialFolderError);
    expect(calls.filter((c) => c.startsWith("rename"))).toEqual(["rename A/fA", "rename B/fB", "rename C/fC"]);
    expect((err as InstanceType<typeof PartialFolderError>).change.parts.map((p) => p.drive_id)).toEqual(["fA", "fC"]);
  });

  it("Löschen: die übrigen Teile landen trotzdem im Papierkorb", async () => {
    failOn = "fB";
    await expect(trashLogicalFolder(folder)).rejects.toThrow(/2 von 3/);
    expect(calls).toEqual(["trash A/fA", "trash B/fB", "trash C/fC", "sync"]);
  });
});

describe("nur der Abgleich danach scheitert", () => {
  it("Umbenennen gilt als erfolgreich (Rückgängig bleibt möglich)", async () => {
    syncFails = true;
    const change = await renameLogicalFolder(folder, "Rom2");
    expect(change.parts).toHaveLength(3);
  });

  it("Löschen gilt als erfolgreich", async () => {
    syncFails = true;
    await expect(trashLogicalFolder(folder)).resolves.toBeUndefined();
  });
});

describe("PathResolver", () => {
  it("nimmt einen Ordner, den es bei Google schon gibt (noch nicht im Index), statt ihn doppelt anzulegen", async () => {
    partsInIndex = false;
    inDrive = ["schon-da"];
    const id = await new PathResolver(accounts).ensure("A", ["Test"]);
    expect(id).toBe("schon-da");
    expect(calls.filter((c) => c.startsWith("create"))).toEqual([]);
  });

  it("legt an, wenn es den Ordner nirgends gibt", async () => {
    partsInIndex = false;
    const id = await new PathResolver(accounts).ensure("A", ["Test"]);
    expect(id).toBe("new-Test");
  });
});

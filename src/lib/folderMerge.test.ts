import { beforeEach, describe, expect, it, vi } from "vitest";

const calls: string[] = [];
let groups: { account_id: string; path: string; drive_ids: string[] }[] = [];
let leftInDrive: string[] = [];
const children: Record<string, string[]> = {};

vi.mock("./google", () => ({
  moveWithin: vi.fn(async (_a: string, id: string, to: string, from: string) => calls.push(`move ${id} ${from}→${to}`)),
  trashItem: vi.fn(async (_a: string, id: string) => calls.push(`trash ${id}`)),
  queryIds: vi.fn(async () => leftInDrive),
}));
vi.mock("./db", () => ({ syncAccounts: vi.fn(async () => ((groups = []), [])), writeLog: async () => undefined }));
vi.mock("./supabase", () => {
  const q = (table: string) => {
    const f: Record<string, string> = {};
    const b = {
      select: () => b,
      eq: (k: string, v: string) => ((f[k] = v), b),
      order: () => b,
      range: async () => ({ data: (children[f.parent_drive_id] ?? []).map((drive_id) => ({ drive_id })), error: null }),
      upsert: async () => ({}),
      delete: () => b,
      then: (r: (v: unknown) => void) => r({ data: table === "item_tags" ? [] : [], error: null }),
    };
    return b;
  };
  return { supabase: { rpc: async () => ({ data: groups, error: null }), from: q } };
});

const { mergeDuplicateFolders } = await import("./folderMerge");

beforeEach(() => {
  calls.length = 0;
  leftInDrive = [];
  groups = [{ account_id: "A", path: "Archiv/Ferien", drive_ids: ["keep", "d1", "d2"] }];
  children.keep = ["x"];
  children.d1 = ["f1", "f2"];
  children.d2 = [];
});

describe("Doppelte Ordner zusammenführen", () => {
  it("verschiebt den Inhalt in den bleibenden Ordner und räumt die leeren Doppel weg", async () => {
    const r = await mergeDuplicateFolders(() => undefined);
    expect(calls).toEqual(["move f1 d1→keep", "move f2 d1→keep", "trash d1", "trash d2"]);
    expect(r).toMatchObject({ merged: 2, moved: 2, failed: [] });
  });

  it("lässt einen Doppel stehen, wenn bei Google noch etwas drin ist", async () => {
    leftInDrive = ["noch-da"];
    const r = await mergeDuplicateFolders(() => undefined);
    expect(calls.filter((c) => c.startsWith("trash"))).toEqual([]);
    expect(r.merged).toBe(0);
  });
});

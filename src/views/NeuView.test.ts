import { describe, expect, it } from "vitest";
import { recentGroup } from "./NeuView";

describe("Zuletzt hinzugefügt: Gruppen", () => {
  const now = new Date(2026, 11, 14, 15, 0);
  it("ordnet nach Tagen ein", () => {
    expect(recentGroup(new Date(2026, 11, 14, 8).toISOString(), now)).toBe("Heute");
    expect(recentGroup(new Date(2026, 11, 13, 23).toISOString(), now)).toBe("Gestern");
    expect(recentGroup(new Date(2026, 11, 9, 12).toISOString(), now)).toBe("Diese Woche");
    expect(recentGroup(new Date(2026, 10, 20).toISOString(), now)).toBe("Letzte 30 Tage");
    expect(recentGroup(new Date(2026, 5, 1).toISOString(), now)).toBe("Früher");
  });
});

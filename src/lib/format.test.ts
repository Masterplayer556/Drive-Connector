import { describe, expect, it } from "vitest";
import { formatBytes } from "./format";

describe("formatBytes", () => {
  it("rundet knapp unter 1 MB nicht auf „1024 KB“", () => {
    expect(formatBytes(1024 * 1024 - 40)).toBe("1.0 MB");
    expect(formatBytes(1024 ** 3 - 1000)).toBe("1.0 GB");
  });

  it("bleibt sonst wie bisher", () => {
    expect(formatBytes(500)).toBe("500 B");
    expect(formatBytes(1023)).toBe("1023 B");
    expect(formatBytes(1536)).toBe("1.5 KB");
    expect(formatBytes(20 * 1024 * 1024)).toBe("20 MB");
    expect(formatBytes(null)).toBe("–");
  });
});

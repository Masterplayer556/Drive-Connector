import { describe, expect, it } from "vitest";
import { BACKUP_KEYS, deviceKind, isFreshInstall, restorable, snapshotOf } from "./deviceBackup";

const store = (o: Record<string, string>) => (k: string) => o[k] ?? null;

describe("Gerätesicherung", () => {
  it("erkennt die Geräteart", () => {
    expect(deviceKind("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)", "iPhone", 5)).toBe("iphone");
    expect(deviceKind("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)", "MacIntel", 5)).toBe("ipad");
    expect(deviceKind("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)", "MacIntel", 0)).toBe("mac");
    expect(deviceKind("Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Win32", 0)).toBe("windows");
    expect(deviceKind("Mozilla/5.0 (Linux; Android 14; Pixel 8)", "Linux armv8l", 5)).toBe("android");
    expect(deviceKind("Mozilla/5.0 (X11; Linux x86_64)", "Linux x86_64", 0)).toBe("linux");
  });

  it("sichert nur bekannte Einstellungen, die gesetzt sind", () => {
    const snap = snapshotOf(store({ "drivepool.theme": '{"theme":"herbst"}', "drivepool.ai": "1", "drivepool.root": "{}" }));
    expect(snap).toEqual({ "drivepool.theme": '{"theme":"herbst"}', "drivepool.ai": "1" });
  });

  it("holt nur fehlende, bekannte Einstellungen zurück", () => {
    const backup = { "drivepool.theme": '{"theme":"herbst"}', "drivepool.ai": "1", "drivepool.accounts": "[]", "drivepool.stillBg": 1 };
    const has = (k: string) => k === "drivepool.ai";
    expect(restorable(backup, has)).toEqual({ "drivepool.theme": '{"theme":"herbst"}' });
    expect(restorable(null, () => false)).toEqual({});
    expect(restorable(["x"], () => false)).toEqual({});
  });

  it("frisch eingerichtet nur ohne eigene Einstellungen und ohne geladene Konten", () => {
    expect(isFreshInstall(store({}))).toBe(true);
    expect(isFreshInstall(store({ "drivepool.accounts": "[]" }))).toBe(false);
    expect(isFreshInstall(store({ [BACKUP_KEYS[0]]: "{}" }))).toBe(false);
    // Zwischenspeicher allein zählen nicht
    expect(isFreshInstall(store({ "drivepool.root": "{}" }))).toBe(true);
  });
});

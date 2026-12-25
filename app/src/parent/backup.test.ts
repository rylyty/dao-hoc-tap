import { describe, expect, it } from "vitest";
import { backupFileName, exportBackup, parseBackup, restoreInto } from "./backup";
import { freshState } from "../store/schema";
import { manifestFixture, mastered } from "../test/fixtures";

const m = manifestFixture();
const NOW = new Date(2026, 11, 24, 18, 30);

describe("backup and restore", () => {
  it("round-trips the saved state exactly", () => {
    const save = { ...freshState(m, NOW), stars: 4, progress: { L1: mastered() }, island: { "0,0,0": "grass" },
      usage: { "2026-12-24": 12 }, badges: ["badge-L1"] };
    const restored = parseBackup(exportBackup(save, NOW), m, NOW);
    expect(JSON.stringify(restored)).toBe(JSON.stringify(save));
  });

  it("names the file with the date", () => {
    expect(backupFileName(NOW)).toBe("dao-hoc-tap-2026-12-24.json");
  });

  it("rejects a file that is not a backup, with a clear message", () => {
    expect(() => parseBackup("not json", m, NOW)).toThrow(/không phải bản sao lưu/);
    expect(() => parseBackup(JSON.stringify({ hello: 1 }), m, NOW)).toThrow(/không phải bản sao lưu/);
  });

  it("does not carry the recovery flag into a restored state", () => {
    const save = { ...freshState(m, NOW), recoveredFromError: true };
    expect(parseBackup(exportBackup(save, NOW), m, NOW).recoveredFromError).toBe(false);
  });

  it("restoring keeps the PIN in use now, so a forgotten old PIN does not come back", () => {
    const old = { ...freshState(m, NOW), stars: 7, settings: { ...freshState(m, NOW).settings, pinHash: "old", pinSalt: "s1", dailyLimitMin: 30 } };
    const now = { ...freshState(m, NOW), settings: { ...freshState(m, NOW).settings, pinHash: "new", pinSalt: "s2" } };
    const restored = restoreInto(now, parseBackup(exportBackup(old, NOW), m, NOW));
    expect(restored.stars).toBe(7);
    expect(restored.settings).toMatchObject({ pinHash: "new", pinSalt: "s2", dailyLimitMin: 30 });
  });
});

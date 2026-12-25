import "fake-indexeddb/auto";
import { describe, expect, it, vi } from "vitest";
import { loadRaw, loadSave, requestPersistence, saveState, unreadableKeys } from "./db";
import { freshState } from "./schema";
import { manifestFixture } from "../test/fixtures";

describe("IndexedDB storage", () => {
  it("returns undefined before anything is saved, then round-trips the state", async () => {
    expect(await loadRaw("db-test-1")).toBeUndefined();
    const s = { ...freshState(manifestFixture(), new Date()), stars: 7 };
    await saveState(s, "db-test-1");
    expect(await loadRaw("db-test-1")).toEqual(s);
  });

  it("asks the browser to keep storage only once", async () => {
    const persist = vi.fn().mockResolvedValue(true);
    const storage = { persist, persisted: vi.fn().mockResolvedValue(false) };
    await requestPersistence(storage);
    await requestPersistence(storage);
    expect(persist).toHaveBeenCalledTimes(1);
  });

  it("keeps an unreadable record under its own key before a fresh state replaces it", async () => {
    const m = manifestFixture();
    const bad = { schemaVersion: 99, stars: 40, island: { "0,0,0": "grass" } };
    await saveState(bad as never, "db-test-2");
    const state = await loadSave(m, new Date(2026, 11, 25, 9, 0), "db-test-2");
    expect(state.recoveredFromError).toBe(true);
    const keys = await unreadableKeys("db-test-2");
    expect(keys).toHaveLength(1);
    expect(await loadRaw("db-test-2", keys[0])).toEqual(bad);
  });

  it("keeps nothing extra for a readable record", async () => {
    await saveState(freshState(manifestFixture(), new Date()), "db-test-3");
    await loadSave(manifestFixture(), new Date(), "db-test-3");
    expect(await unreadableKeys("db-test-3")).toEqual([]);
  });
});

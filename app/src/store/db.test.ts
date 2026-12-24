import "fake-indexeddb/auto";
import { describe, expect, it, vi } from "vitest";
import { loadRaw, requestPersistence, saveState } from "./db";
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
});

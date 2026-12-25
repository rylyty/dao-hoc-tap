import { describe, expect, it } from "vitest";
import { checkPin, hashPin, isValidPin, withPin } from "./pin";
import { freshState } from "../store/schema";
import { manifestFixture } from "../test/fixtures";

const settings = () => freshState(manifestFixture(), new Date(2026, 11, 24)).settings;

describe("parent PIN", () => {
  it("accepts exactly 4 digits", () => {
    expect(isValidPin("0427")).toBe(true);
    expect(isValidPin("427")).toBe(false);
    expect(isValidPin("12a4")).toBe(false);
  });

  it("stores a salted SHA-256, never the PIN itself", async () => {
    const s = await withPin(settings(), "0427");
    expect(s.pinSalt).toMatch(/^[0-9a-f]{32}$/);
    expect(s.pinHash).toMatch(/^[0-9a-f]{64}$/);
    expect(s.pinHash).toBe(await hashPin("0427", s.pinSalt!));
    expect(JSON.stringify(s)).not.toContain("0427");
    const again = await withPin(settings(), "0427");
    expect(again.pinHash).not.toBe(s.pinHash);
  });

  it("lets the right PIN in and keeps a wrong one out", async () => {
    const s = await withPin(settings(), "0427");
    expect(await checkPin(s, "0427")).toBe(true);
    expect(await checkPin(s, "1234")).toBe(false);
    expect(await checkPin(settings(), "0427")).toBe(false);
  });

  it("refuses to store an invalid PIN", async () => {
    await expect(withPin(settings(), "12")).rejects.toThrow(/4 chữ số/);
  });
});

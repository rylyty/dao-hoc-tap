import { describe, expect, it } from "vitest";
import { lookOf, partsOf, placeBeside, type Part } from "./sceneryLook";

const inside = (p: Part) =>
  [[p.x, p.sx], [p.y, p.sy], [p.z, p.sz]].every(([c, s]) => c - s / 2 >= 0 && c + s / 2 <= 1);
const isFullCube = (parts: Part[]) => parts.length === 1 && parts[0].sx === 1 && parts[0].sy === 1 && parts[0].sz === 1;

describe("scenery looks", () => {
  it("a bush is a clump of small cubes, not one building block", () => {
    const parts = partsOf(lookOf("bush", "0,0,0", new Map()));
    expect(parts.length).toBeGreaterThan(1);
    expect(parts.every((p) => p.sx < 1 && p.sy < 1 && p.sz < 1)).toBe(true);
  });

  it("a lone rock is a few low pebbles", () => {
    const parts = partsOf(lookOf("rock", "0,0,0", new Map([["0,0,0", "rock"]])));
    expect(parts.length).toBeGreaterThan(1);
    expect(Math.max(...parts.map((p) => p.y + p.sy / 2))).toBeLessThanOrEqual(0.3);
  });

  it("rocks stacked into a boulder are lumpy, not plain cubes", () => {
    const scenery = new Map([["0,0,0", "rock"], ["0,1,0", "rock"]]);
    expect(lookOf("rock", "0,0,0", scenery)).toBe("boulder");
    expect(lookOf("rock", "0,1,0", scenery)).toBe("boulder");
    expect(isFullCube(partsOf("boulder"))).toBe(false);
  });

  it("flowers stay half-size cubes and tree parts stay whole cubes", () => {
    expect(partsOf(lookOf("flower_red", "0,0,0", new Map()))).toEqual([{ x: 0.5, y: 0.25, z: 0.5, sx: 0.5, sy: 0.5, sz: 0.5 }]);
    expect(isFullCube(partsOf(lookOf("leaves", "0,3,0", new Map())))).toBe(true);
  });

  it("every part of every look stays inside its own cell", () => {
    for (const look of ["cube", "small", "bush", "pebbles", "boulder"] as const) expect(partsOf(look).every(inside)).toBe(true);
  });

  it("a tap on any face places in the cell beside that face", () => {
    expect(placeBeside({ x: 2, y: 0, z: -3 }, { x: 0, y: 1, z: 0 })).toEqual({ x: 2, y: 1, z: -3 });
    expect(placeBeside({ x: 2, y: 0, z: -3 }, { x: -0.9999, y: 0.0001, z: 0 })).toEqual({ x: 1, y: 0, z: -3 });
  });
});

/** The big world (tools/build_world.py → content/world.json): areas, ground heights, water and scenery cubes. */

export const WORLD_BASE = `${import.meta.env?.BASE_URL ?? "/"}content/`;
const B36 = "0123456789abcdefghijklmnopqrstuvwxyz";

export interface WorldArea { id: string; subject: string | null; topic: string | null; name: string; ground: string; side: string }

/** world.json as written by the content tools (JSON keys kept as-is). */
export interface WorldFile {
  schema_version: number;
  bounds: { min_x: number; min_z: number; size_x: number; size_z: number };
  areas: WorldArea[];
  area_rows: string[];
  height_rows: string[];
  scenery_types: { id: string; color: string }[];
  scenery: Record<string, string[]>;
}

export interface World {
  bounds: { minX: number; minZ: number; sizeX: number; sizeZ: number };
  areas: WorldArea[];
  /** One string per z row, one char per x: the area's index in base 36, or "." for no ground. */
  areaRows: string[];
  /** Same layout: ground height "0"–"3", or "w" for water (surface height 0). */
  heightRows: string[];
  sceneryColors: Record<string, string>;
  /** Scenery cube "x,y,z" → scenery type. */
  scenery: Map<string, string>;
}

function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

/** Checks the shape of a downloaded world file; throws a readable error instead of failing later. */
export function parseWorld(raw: unknown): World {
  if (!isObject(raw)) throw new Error("world: not an object");
  const f = raw as unknown as WorldFile;
  if (f.schema_version !== 1) throw new Error(`world: unsupported schema_version ${String(f.schema_version)}`);
  const b = f.bounds;
  if (!isObject(b) || ![b.min_x, b.min_z, b.size_x, b.size_z].every(Number.isInteger)) throw new Error("world: bad bounds");
  for (const key of ["areas", "area_rows", "height_rows", "scenery_types"] as const) {
    if (!Array.isArray(f[key])) throw new Error(`world: ${key} must be a list`);
  }
  for (const rows of [f.area_rows, f.height_rows]) {
    if (rows.length !== b.size_z || rows.some((r) => typeof r !== "string" || r.length !== b.size_x)) {
      throw new Error("world: rows do not match the bounds");
    }
  }
  const scenery = new Map<string, string>();
  for (const [type, keys] of Object.entries(isObject(f.scenery) ? f.scenery : {})) {
    for (const key of keys) scenery.set(key, type);
  }
  return {
    bounds: { minX: b.min_x, minZ: b.min_z, sizeX: b.size_x, sizeZ: b.size_z },
    areas: f.areas,
    areaRows: f.area_rows,
    heightRows: f.height_rows,
    sceneryColors: Object.fromEntries(f.scenery_types.map((t) => [t.id, t.color])),
    scenery,
  };
}

export async function loadWorld(base = WORLD_BASE, fetchFn: typeof fetch = fetch): Promise<World> {
  const url = `${base}world.json`;
  const res = await fetchFn(url);
  if (!res.ok) throw new Error(`content: ${url} answered ${res.status}`);
  return parseWorld(await res.json());
}

function cellChar(rows: string[], w: World, x: number, z: number): string | null {
  const col = x - w.bounds.minX;
  const row = z - w.bounds.minZ;
  if (col < 0 || row < 0 || col >= w.bounds.sizeX || row >= w.bounds.sizeZ) return null;
  return rows[row][col];
}

/** The area a cell belongs to, or null outside the world (or on a "." cell kept for later subjects). */
export function areaAt(w: World, x: number, z: number): WorldArea | null {
  const c = cellChar(w.areaRows, w, x, z);
  if (c === null || c === ".") return null;
  return w.areas[B36.indexOf(c)] ?? null;
}

export function isWater(w: World, x: number, z: number): boolean {
  return cellChar(w.heightRows, w, x, z) === "w";
}

/** Top of the ground: his blocks start at this y. Water counts as 0 (he can build bridges on it). */
export function groundHeight(w: World, x: number, z: number): number {
  const c = cellChar(w.heightRows, w, x, z);
  return c === null || c === "w" ? 0 : Number(c);
}

/** Open areas: the start forest, and the area of every mastered topic (landPatches holds topic ids). */
export function openAreaIds(w: World, landPatches: string[]): Set<string> {
  const open = new Set(["start"]);
  for (const a of w.areas) if (a.topic && landPatches.includes(a.topic)) open.add(a.id);
  return open;
}

export function areaCells(w: World, areaId: string): { x: number; z: number }[] {
  const index = w.areas.findIndex((a) => a.id === areaId);
  if (index < 0) return [];
  const ch = B36[index];
  const out: { x: number; z: number }[] = [];
  w.areaRows.forEach((row, r) => {
    for (let c = 0; c < row.length; c++) if (row[c] === ch) out.push({ x: w.bounds.minX + c, z: w.bounds.minZ + r });
  });
  return out;
}

/** The middle of an area (its average cell, moved onto the nearest cell of the area if it falls outside). */
export function areaCentre(w: World, areaId: string): { x: number; z: number } {
  const cells = areaCells(w, areaId);
  if (cells.length === 0) return { x: 0, z: 0 };
  const mx = cells.reduce((s, c) => s + c.x, 0) / cells.length;
  const mz = cells.reduce((s, c) => s + c.z, 0) / cells.length;
  const guess = { x: Math.round(mx) || 0, z: Math.round(mz) || 0 };
  if (areaAt(w, guess.x, guess.z)?.id === areaId) return guess;
  return cells.reduce((best, c) => (Math.hypot(c.x - mx, c.z - mz) < Math.hypot(best.x - mx, best.z - mz) ? c : best));
}

/** "Mở vùng …!" for the first of these topics that has an area, else null. */
export function areaOpenedText(w: World, topicIds: string[]): string | null {
  for (const t of topicIds) {
    const area = w.areas.find((a) => a.topic === t);
    if (area) return `Mở vùng ${area.name}!`;
  }
  return null;
}

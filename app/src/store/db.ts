import { openDB } from "idb";
import type { Manifest } from "../content/manifest";
import { migrate, type SaveState } from "./schema";

const DB_NAME = "learning-island";
const STORE = "state";
const KEY = "save";
const UNREADABLE_PREFIX = "unreadable-";

function db(name: string) {
  return openDB(name, 1, {
    upgrade(d) {
      d.createObjectStore(STORE);
    },
  });
}

/** The stored record as-is (may be anything); undefined when nothing was saved yet. */
export async function loadRaw(name = DB_NAME, key = KEY): Promise<unknown> {
  return (await db(name)).get(STORE, key);
}

/**
 * The saved state for this content. A record that cannot be read is first kept under its own
 * "unreadable-<time>" key, so the fresh state that replaces it never destroys it.
 */
export async function loadSave(m: Manifest, now: Date, name = DB_NAME): Promise<SaveState> {
  const raw = await loadRaw(name);
  const state = migrate(raw, m, now);
  if (state.recoveredFromError && raw !== undefined) {
    await (await db(name)).put(STORE, raw, `${UNREADABLE_PREFIX}${now.toISOString()}`);
  }
  return state;
}

export async function unreadableKeys(name = DB_NAME): Promise<string[]> {
  const keys = await (await db(name)).getAllKeys(STORE);
  return keys.map(String).filter((k) => k.startsWith(UNREADABLE_PREFIX));
}

export async function saveState(state: SaveState, name = DB_NAME): Promise<void> {
  await (await db(name)).put(STORE, state, KEY);
}

export async function eraseAll(name = DB_NAME): Promise<void> {
  await (await db(name)).delete(STORE, KEY);
}

interface StorageManagerLike {
  persist(): Promise<boolean>;
  persisted(): Promise<boolean>;
}

const asked = new WeakSet<object>();

/** Ask the browser not to clear our storage. Asks at most once per storage manager. */
export async function requestPersistence(storage: StorageManagerLike | undefined = globalThis.navigator?.storage): Promise<boolean> {
  if (!storage || asked.has(storage)) return false;
  asked.add(storage);
  if (await storage.persisted()) return true;
  return storage.persist();
}

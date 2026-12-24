import { openDB } from "idb";
import type { SaveState } from "./schema";

const DB_NAME = "learning-island";
const STORE = "state";
const KEY = "save";

function db(name: string) {
  return openDB(name, 1, {
    upgrade(d) {
      d.createObjectStore(STORE);
    },
  });
}

/** The stored record as-is (may be anything); undefined when nothing was saved yet. */
export async function loadRaw(name = DB_NAME): Promise<unknown> {
  return (await db(name)).get(STORE, KEY);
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

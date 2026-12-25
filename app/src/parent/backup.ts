import type { Manifest } from "../content/manifest";
import { dateKey } from "../engine/dailyLimit";
import { migrate, type SaveState } from "../store/schema";

const FORMAT = "learning-island-backup";
const VERSION = 1;
const NOT_A_BACKUP = "Tệp này không phải bản sao lưu của Đảo Học Tập.";

export function backupFileName(now: Date): string {
  return `dao-hoc-tap-${dateKey(now)}.json`;
}

/** The whole saved state as a JSON file body. */
export function exportBackup(save: SaveState, now: Date): string {
  return JSON.stringify({ format: FORMAT, version: VERSION, exportedAt: now.toISOString(), save: { ...save, recoveredFromError: false } });
}

/** Read a backup file back into a valid state for this content; throws a message for the parent if it isn't one. */
export function parseBackup(text: string, m: Manifest, now: Date): SaveState {
  let raw: unknown;
  try {
    raw = JSON.parse(text);
  } catch {
    throw new Error(NOT_A_BACKUP);
  }
  const file = raw as { format?: unknown; save?: unknown };
  if (typeof raw !== "object" || raw === null || file.format !== FORMAT || typeof file.save !== "object") {
    throw new Error(NOT_A_BACKUP);
  }
  const save = migrate(file.save, m, now);
  if (save.recoveredFromError) throw new Error(NOT_A_BACKUP);
  return save;
}

/** A restored state keeps the PIN in use now: the parent just proved they know it, and the file may hold a forgotten one. */
export function restoreInto(current: SaveState, restored: SaveState): SaveState {
  return { ...restored, settings: { ...restored.settings, pinHash: current.settings.pinHash, pinSalt: current.settings.pinSalt } };
}

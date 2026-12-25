import type { Settings } from "../store/schema";

const SALT_BYTES = 16;

export function isValidPin(pin: string): boolean {
  return /^\d{4}$/.test(pin);
}

const hex = (bytes: ArrayBuffer | Uint8Array) =>
  Array.from(bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes), (b) => b.toString(16).padStart(2, "0")).join("");

/** SHA-256 of salt + PIN (SubtleCrypto), as hex. */
export async function hashPin(pin: string, salt: string): Promise<string> {
  return hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${salt}:${pin}`)));
}

/** Settings with a new PIN: a fresh random salt and the salted hash; the PIN itself is never stored. */
export async function withPin(settings: Settings, pin: string): Promise<Settings> {
  if (!isValidPin(pin)) throw new Error("Mã PIN cần đúng 4 chữ số.");
  const salt = hex(crypto.getRandomValues(new Uint8Array(SALT_BYTES)));
  return { ...settings, pinSalt: salt, pinHash: await hashPin(pin, salt) };
}

export async function checkPin(settings: Settings, pin: string): Promise<boolean> {
  if (!settings.pinHash || !settings.pinSalt || !isValidPin(pin)) return false;
  return (await hashPin(pin, settings.pinSalt)) === settings.pinHash;
}

import { expect, type Page } from "@playwright/test";

const CONTENT = "/content/grade2/math/";

interface Q { id: string; type: string; answer: number | number[] | string[]; choices?: string[] }
type Save = Record<string, unknown> & { progress: Record<string, unknown> };

/** Open the app fresh: empty storage, speech recorded instead of played. */
export async function openFresh(page: Page) {
  await page.addInitScript(() => {
    const w = window as unknown as { __spoken: string[] };
    w.__spoken = [];
    // WebKit builds without speech have no speechSynthesis at all: provide a recorder in its place.
    const synth = { speak: (u: { text: string }) => { w.__spoken.push(u.text); }, cancel: () => {}, getVoices: () => [] };
    Object.defineProperty(window, "speechSynthesis", { value: synth, configurable: true });
    if (!("SpeechSynthesisUtterance" in window)) {
      Object.defineProperty(window, "SpeechSynthesisUtterance", {
        value: class { text: string; lang = ""; rate = 1; voice = null; constructor(t: string) { this.text = t; } },
        configurable: true,
      });
    }
  });
  await page.goto("/");
  await page.evaluate(() => new Promise<void>((resolve) => {
    const req = indexedDB.deleteDatabase("learning-island");
    req.onsuccess = req.onerror = req.onblocked = () => resolve();
  }));
  await page.reload();
  await expect(page.getByRole("button", { name: /Học/ })).toBeVisible();
}

/** Change the saved state on the device, then reload the app. */
export async function patchSave(page: Page, patch: (s: Save) => Save) {
  const fn = patch.toString();
  await page.evaluate(async (src) => {
    const change = new Function(`return (${src})`)() as (s: unknown) => unknown;
    const db = await new Promise<IDBDatabase>((res, rej) => {
      const r = indexedDB.open("learning-island", 1);
      r.onsuccess = () => res(r.result);
      r.onerror = () => rej(r.error);
    });
    const get = () => new Promise<unknown>((res) => {
      const r = db.transaction("state").objectStore("state").get("save");
      r.onsuccess = () => res(r.result);
    });
    const save = await get();
    if (!save) throw new Error("nothing saved yet");
    await new Promise<void>((res) => {
      const tx = db.transaction("state", "readwrite");
      tx.objectStore("state").put(change(save), "save");
      tx.oncomplete = () => res();
    });
    db.close();
  }, fn);
  await page.reload();
}

async function questionFor(page: Page, id: string): Promise<Q> {
  const [, lesson, level] = id.split("-");
  const pool = await (await page.request.get(`${CONTENT}pools/${lesson}-${level}.json`)).json();
  const q = pool.questions.find((x: Q) => x.id === id);
  if (!q) throw new Error(`question ${id} not in pool`);
  return q;
}

export async function currentQuestion(page: Page) {
  const card = page.getByTestId("question");
  await expect(card).toBeVisible();
  return {
    id: (await card.getAttribute("data-question-id"))!,
    level: Number(await card.getAttribute("data-level")),
    warmup: (await card.getAttribute("data-warmup")) === "true",
  };
}

const otherSign = (s: string) => (s === "<" ? ">" : "<");

/** Answer the question on screen, right or wrong, and press Kiểm tra. Returns its id. */
export async function answer(page: Page, correct: boolean, press: "tap" | "double-tap" = "tap"): Promise<string> {
  const { id } = await currentQuestion(page);
  const q = await questionFor(page, id);
  if (q.type === "gapfill") {
    const answers = q.answer as string[];
    for (let i = 0; i < answers.length; i++) {
      const a = answers[i];
      if (["<", ">", "="].includes(a)) {
        await page.getByRole("button", { name: `Chỗ trống ${i + 1}` }).click();
        await page.getByRole("button", { name: `Dấu ${correct ? a : otherSign(a)}`, exact: true }).click();
      } else {
        await page.getByRole("textbox", { name: `Chỗ trống ${i + 1}` }).fill(correct ? a : String(Number(a) + 1));
      }
    }
  } else {
    const n = q.choices!.length;
    const pick = correct ? (q.answer as number) : ((q.answer as number) + 1) % n;
    await page.getByRole("group", { name: "Chọn đáp án" }).getByRole("button").nth(pick).click();
  }
  const check = page.getByRole("button", { name: "Kiểm tra" });
  if (press === "double-tap") await check.dblclick();
  else await check.click();
  return id;
}

export async function next(page: Page) {
  await page.getByRole("button", { name: "Câu tiếp theo" }).click();
}

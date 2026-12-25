import { expect, test } from "@playwright/test";
import { answer, currentQuestion, next, openFresh, patchSave } from "./helpers";

test("a new player gets no warm-ups and finishes a round of 5", async ({ page }) => {
  await openFresh(page);
  await page.getByRole("button", { name: /Học/ }).click();
  for (let i = 0; i < 5; i++) {
    const q = await currentQuestion(page);
    expect(q.warmup).toBe(false);
    await answer(page, true);
    await expect(page.getByText(/Đúng rồi/)).toBeVisible();
    await next(page);
  }
  await expect(page.getByRole("heading", { name: "Xong một lượt!" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Học tiếp" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Đi xây đảo" })).toBeVisible();
});

test("a session opens with 2 warm-ups from mastered lessons", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, progress: { "g2-math-b01": { level: 3, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: true } } }));
  await page.getByRole("button", { name: /Học/ }).click();
  for (let i = 0; i < 2; i++) {
    const q = await currentQuestion(page);
    expect(q.warmup).toBe(true);
    expect(q.id).toMatch(/^g2m-b01-L2-/);
    await answer(page, true);
    await next(page);
  }
  const q = await currentQuestion(page);
  expect(q.warmup).toBe(false);
  expect(q.id).toMatch(/^g2m-b02-L1-/);
});

test("a wrong answer shows the steps, then a new question; two wrongs step back to level 1 with the picture", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, progress: { "g2-math-b01": { level: 2, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: false } } }));
  await page.getByRole("button", { name: /Học/ }).click();
  expect((await currentQuestion(page)).level).toBe(2);
  const first = await answer(page, false);
  const review = page.getByRole("region", { name: "Cùng xem lại" });
  await expect(review).toBeVisible();
  await expect(review.getByRole("listitem").first()).toBeVisible();
  await next(page);
  expect((await currentQuestion(page)).id).not.toBe(first);
  await answer(page, false);
  await next(page);
  const stepped = await currentQuestion(page);
  expect(stepped.level).toBe(1);
  await expect(page.getByText("Gợi ý: nhìn hình")).toBeVisible();
  await expect(page.getByTestId("question").locator("img").first()).toBeVisible();
  // the hint is the question's own picture (answer hidden), never the worked solution
  const srcs = await page.getByTestId("question").locator("img.prompt-image").evaluateAll((imgs) => imgs.map((i) => i.getAttribute("src")));
  expect(srcs.length).toBeGreaterThan(0);
  expect(srcs.every((src) => src!.includes("-prompt"))).toBe(true);
});

test("blanks are inputs that take digits only, and the speaker reads the question", async ({ page }) => {
  await openFresh(page);
  await page.getByRole("button", { name: /Học/ }).click();
  const card = page.getByTestId("question");
  await expect(card).toBeVisible();
  await expect(card).not.toContainText("[ ]");
  // find a digit blank: answer other questions, and start another round if a round of 5 has none
  const box = page.getByRole("textbox", { name: "Chỗ trống 1" });
  const moreRounds = page.getByRole("button", { name: "Học tiếp" });
  for (let i = 0; i < 20 && !(await box.count()); i++) {
    if (await moreRounds.count()) await moreRounds.click();
    else { await answer(page, true); await next(page); }
    await expect(page.getByTestId("question").or(moreRounds)).toBeVisible();
  }
  await box.fill("4a2b");
  await expect(box).toHaveValue("42");
  const before = await page.evaluate(() => (window as unknown as { __spoken: string[] }).__spoken.length);
  await page.getByRole("button", { name: "Đọc to" }).click();
  const spoken = await page.evaluate(() => (window as unknown as { __spoken: string[] }).__spoken);
  expect(spoken.length).toBe(before + 1);
  expect(spoken.at(-1)).toContain("chỗ trống");
});

test("a double tap on Kiểm tra records the answer once", async ({ page }) => {
  await openFresh(page);
  await page.getByRole("button", { name: /Học/ }).click();
  await answer(page, true, "double-tap");
  await expect(page.getByRole("region", { name: "Cùng xem lại" }).or(page.getByText("Đúng rồi!"))).toBeVisible();
  await expect(page.locator(".round-slots li.won, .round-slots li.tried")).toHaveCount(1);
  await expect(page.getByText(/\+2 khối/)).toBeVisible();
});


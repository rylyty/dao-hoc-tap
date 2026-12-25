import { expect, test } from "@playwright/test";
import { answer, currentQuestion, next, openFresh, patchSave } from "./helpers";


test("mastering a lesson shows a badge toast, fills the trophy hall and brings its creature to the island", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, progress: {
    "g2-math-b01": { level: 3, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: true },
    "g2-math-b02": { level: 3, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: true },
    "g2-math-b03": { level: 3, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: true },
    "g2-math-b06": { level: 3, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: true },
    "g2-math-b04": { level: 3, recent: [true, true, true], wrongStreak: 0, stepBackLeft: 0, mastered: false },
  } }));
  await page.getByRole("button", { name: "Học ▶" }).click();
  while ((await currentQuestion(page)).warmup) {
    await answer(page, true);
    await next(page);
  }
  expect((await currentQuestion(page)).id).toMatch(/^g2m-b04-L3-/);
  await answer(page, true);
  await expect(page.getByRole("status").filter({ hasText: "Huy hiệu mới: Bài 4" })).toBeVisible();
  await expect(page.getByRole("status").filter({ hasText: "Bạn mới trên đảo: Vịt Vàng" })).toBeVisible();
  await page.getByRole("button", { name: "Về nhà" }).click();
  await expect(page.getByRole("list", { name: "Bạn trên đảo" })).toContainText("Vịt Vàng");
  await page.getByRole("button", { name: "Phòng cúp" }).click();
  await expect(page.getByRole("listitem").filter({ hasText: /Bài 4(?!\d)/ })).toHaveAttribute("data-earned", "true");
  await expect(page.getByRole("listitem").filter({ hasText: /Bài 5(?!\d)/ })).toHaveAttribute("data-earned", "false");
  await page.getByRole("button", { name: "Về nhà" }).click();
  await page.getByRole("button", { name: "Bộ sưu tập" }).click();
  await expect(page.getByRole("listitem").filter({ hasText: "Vịt Vàng" })).toHaveAttribute("data-found", "true");
});

test("the topic map shows locked lessons with a lock and opens an unlocked one", async ({ page }) => {
  await openFresh(page);
  await page.getByRole("button", { name: "Bản đồ" }).click();
  await expect(page.getByRole("button", { name: /^Bài 3:.*đang khoá/ })).toBeDisabled();
  await expect(page.getByRole("button", { name: /^Bài 1:.*chưa học/ })).toBeEnabled();
  await page.getByRole("button", { name: /^Bài 1:.*chưa học/ }).click();
  expect((await currentQuestion(page)).id).toMatch(/^g2m-b01-L1-/);
});

test("with every block used up the mascot suggests a lesson", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, inventory: { grass: 0, dirt: 0, wood: 0 } }));
  await expect(page.getByRole("note", { name: "Mây nói" })).toContainText("Mình học một bài để có thêm khối");
});

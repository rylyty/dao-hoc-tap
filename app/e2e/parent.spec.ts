import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { answer, currentQuestion, next, openFresh, patchSave } from "./helpers";

async function typePin(page: Page, pin: string) {
  for (const d of pin) await page.getByRole("group", { name: "Nhập mã PIN" }).getByRole("button", { name: d, exact: true }).click();
}

async function enterParent(page: Page, pin = "2468") {
  await page.getByRole("button", { name: "Bố mẹ" }).click();
  await typePin(page, pin);
}

async function firstParentVisit(page: Page, pin = "2468") {
  await page.getByRole("button", { name: "Bố mẹ" }).click();
  await expect(page.getByRole("heading", { name: "Tạo mã PIN cho bố mẹ" })).toBeVisible();
  await typePin(page, pin);
  await typePin(page, pin);
  await expect(page.getByRole("heading", { name: "Góc bố mẹ" })).toBeVisible();
}

test("the first visit sets a PIN; a wrong PIN is refused and the right one opens the parent screen", async ({ page }) => {
  await openFresh(page);
  await firstParentVisit(page);
  await page.getByRole("button", { name: "Về nhà" }).click();
  await enterParent(page, "1111");
  await expect(page.getByText("Sai mã PIN")).toBeVisible();
  await typePin(page, "2468");
  await expect(page.getByRole("heading", { name: "Góc bố mẹ" })).toBeVisible();
});

test("a forgotten PIN erases everything only after the parent confirms", async ({ page }) => {
  await openFresh(page);
  await firstParentVisit(page);
  await page.getByRole("button", { name: "Về nhà" }).click();
  await patchSave(page, (s) => ({ ...s, stars: 9 }));
  await page.getByRole("button", { name: "Bố mẹ" }).click();
  await page.getByRole("button", { name: "Quên mã PIN?" }).click();
  await page.getByRole("button", { name: "Không xoá" }).click();
  await page.getByRole("button", { name: "Về nhà" }).click();
  await expect(page.getByLabel("9 ngôi sao")).toBeVisible();
  await page.getByRole("button", { name: "Bố mẹ" }).click();
  await page.getByRole("button", { name: "Quên mã PIN?" }).click();
  const erase = page.getByRole("button", { name: "Xoá toàn bộ dữ liệu" });
  await expect(erase).toBeDisabled();
  const check = page.getByRole("textbox", { name: /Bố mẹ trả lời/ });
  const [, a, b] = (await check.getAttribute("aria-label"))!.match(/(\d+) nhân (\d+)/)!;
  await check.fill("12");
  await expect(erase).toBeDisabled();
  await check.fill(String(Number(a) * Number(b)));
  await erase.click();
  await expect(page.getByLabel("0 ngôi sao")).toBeVisible();
});

test("at the daily limit he sees goodbye until a parent adds time", async ({ page }) => {
  await openFresh(page);
  await firstParentVisit(page);
  await page.getByRole("button", { name: "Về nhà" }).click();
  await patchSave(page, (s) => {
    const d = new Date();
    const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    return { ...s, settings: { ...(s.settings as object), dailyLimitMin: 20 }, usage: { [key]: 20 } };
  });
  await expect(page.getByRole("heading", { name: "Hẹn con ngày mai nhé!" })).toBeVisible();
  await expect(page.locator("canvas")).toHaveCount(0);
  await enterParent(page);
  await page.getByRole("button", { name: "Thêm 10 phút hôm nay" }).click();
  await page.getByRole("button", { name: "Về nhà" }).click();
  await expect(page.locator("canvas")).toBeVisible();
});

test("when time runs out mid-question he finishes it, then sees goodbye", async ({ page }) => {
  await page.clock.install();
  await openFresh(page);
  await patchSave(page, (s) => {
    const d = new Date();
    const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    return { ...s, settings: { ...(s.settings as object), dailyLimitMin: 20 }, usage: { [key]: 19 } };
  });
  await expect(page.getByText(/Còn \d+ phút/)).toBeVisible();
  await page.getByRole("button", { name: "Học ▶" }).click();
  await currentQuestion(page);
  await page.clock.fastForward("01:05");
  await expect(page.getByTestId("question")).toBeVisible();
  await answer(page, true);
  await next(page);
  await expect(page.getByRole("heading", { name: "Hẹn con ngày mai nhé!" })).toBeVisible();
});

test("progress, bonus blocks, reporting a question, and backup → restore", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, stars: 3,
    progress: { "g2-math-b01": { level: 2, recent: [false], wrongStreak: 1, stepBackLeft: 0, mastered: false } },
    mistakes: { "g2-math-b01": ["g2m-b01-L1-001"] } }));
  await firstParentVisit(page);
  const progress = page.getByRole("region", { name: "Tiến độ" });
  await expect(progress.getByRole("row", { name: /Bài 1 .*mức 2/ })).toBeVisible();
  await expect(progress.getByRole("row", { name: /Bài 2 .*chưa học/ })).toBeVisible();
  await expect(progress.getByRole("row", { name: /Bài 3 .*đang khoá/ })).toBeVisible();
  await progress.getByText("1 câu sai").click();
  const pool = await (await page.request.get("/content/grade2/math/pools/b01-L1.json")).json();
  const wrong = pool.questions.find((q: { id: string }) => q.id === "g2m-b01-L1-001");
  await expect(progress.getByText(wrong.prompt.text, { exact: true })).toBeVisible();
  await expect(progress.getByText(wrong.solution.steps[0], { exact: true }).first()).toBeVisible();
  await progress.getByRole("button", { name: "Báo câu này sai" }).click();
  await expect(progress.getByText("Đã báo, câu này sẽ không hiện nữa")).toBeVisible();
  await expect(page.getByRole("region", { name: "Phút chơi 14 ngày qua" }).getByRole("listitem")).toHaveCount(14);

  const bonus = page.getByRole("region", { name: "Tặng khối" });
  await bonus.getByRole("button", { name: "Gỗ" }).click();
  await bonus.getByRole("button", { name: "Tặng 10 khối" }).click();
  await expect(bonus.getByText("Đã tặng 10 khối Gỗ")).toBeVisible();

  const [download] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Tải bản sao lưu" }).click()]);
  const path = await download.path();
  const text = readFileSync(path, "utf-8");
  expect(JSON.parse(text).save.stars).toBe(3);
  await page.getByRole("button", { name: "Về nhà" }).click();
  await expect(page.getByRole("button", { name: /^Gỗ/ })).toContainText("20");
  await patchSave(page, (s) => ({ ...s, stars: 0 }));
  await enterParent(page);
  await page.getByLabel("Chọn tệp sao lưu").setInputFiles({ name: "backup.json", mimeType: "application/json", buffer: Buffer.from(text) });
  await page.getByRole("button", { name: "Khôi phục từ tệp này" }).click();
  await page.getByRole("button", { name: "Về nhà" }).click();
  await expect(page.getByLabel("3 ngôi sao")).toBeVisible();
});

test("a parent can empty the island; every block goes back to his hotbar", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, island: { "0,0,0": "grass", "0,1,0": "grass" } }));
  await expect(page.getByText("2 khối trên đảo")).toBeVisible();
  await firstParentVisit(page);
  const island = page.getByRole("region", { name: "Đảo của con" });
  await expect(island.getByText("Trên đảo có 2 khối.")).toBeVisible();
  await island.getByRole("button", { name: "Dọn sạch đảo" }).click();
  await island.getByRole("button", { name: "Đúng, dọn sạch" }).click();
  await expect(island.getByText("Đã dọn sạch đảo: 2 khối đã về túi của con.")).toBeVisible();
  await page.getByRole("button", { name: "Về nhà" }).click();
  await expect(page.getByText("0 khối trên đảo")).toBeVisible();
  await expect(page.getByRole("button", { name: /^Cỏ/ })).toContainText("12");
});

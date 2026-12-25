import { expect, test, type Page } from "@playwright/test";
import { openFresh, patchSave } from "./helpers";

const BASE = "/content/grade2/math/";
const MID = "Thử thách giữa kì 1";
const END = "Thử thách cuối kì 1";

interface PaperQ { id: string; type: string; answer: number | string[]; choices?: string[] }

async function paperQuestions(page: Page, id = "de-01"): Promise<PaperQ[]> {
  const paper = await (await page.request.get(`${BASE}papers/${id}.json`)).json();
  return paper.sections.flatMap((s: { questions: PaperQ[] }) => s.questions);
}

async function masterAll(page: Page, topics?: number) {
  const manifest = await (await page.request.get(`${BASE}manifest.json`)).json();
  const ids: string[] = manifest.topics.slice(0, topics).flatMap((t: { lessons: { id: string }[] }) => t.lessons.map((l) => l.id));
  const done = { level: 3, recent: [], wrongStreak: 0, stepBackLeft: 0, mastered: true };
  const progress = JSON.stringify(Object.fromEntries(ids.map((id) => [id, done])));
  // patchSave sends the function's source to the page, so the data is written into it
  const patch = new Function("s", `return { ...s, progress: ${progress} };`) as Parameters<typeof patchSave>[1];
  await patchSave(page, patch);
}

async function fill(page: Page, q: PaperQ, right: boolean) {
  const card = page.getByTestId("paper-question");
  await expect(card).toHaveAttribute("data-question-id", q.id);
  if (q.type !== "gapfill") {
    const idx = right ? (q.answer as number) : ((q.answer as number) + 1) % q.choices!.length;
    await card.getByRole("group", { name: "Chọn đáp án" }).getByRole("button").nth(idx).click();
    return;
  }
  const answers = q.answer as string[];
  for (let i = 0; i < answers.length; i++) {
    await card.locator(".blank").nth(i).click();
    const signs = ["<", ">", "="];
    const wrong = signs.includes(answers[i]) ? signs.find((x) => x !== answers[i])! : String(Number(answers[i]) + 1);
    const a = right ? answers[i] : wrong;
    if (["<", ">", "="].includes(a)) await card.getByRole("button", { name: `Dấu ${a}`, exact: true }).click();
    else for (const d of a) await card.getByRole("group", { name: "Bàn phím số" }).getByRole("button", { name: d, exact: true }).click();
  }
}

async function doPaper(page: Page, right: (i: number) => boolean, id = "de-01") {
  const qs = await paperQuestions(page, id);
  await page.getByRole("button", { name: "Bắt đầu" }).click();
  for (let i = 0; i < qs.length; i++) {
    await fill(page, qs[i], right(i));
    await page.getByRole("button", { name: i < qs.length - 1 ? "Câu tiếp" : "Nộp bài" }).click();
  }
}

test("the mid-term challenge stays locked until topics 1–3 are mastered", async ({ page }) => {
  await openFresh(page);
  await page.getByRole("button", { name: "Bản đồ" }).click();
  const gate = page.getByRole("region", { name: MID });
  await expect(gate.getByRole("button", { name: MID })).toBeDisabled();
  await expect(gate.getByText("Giỏi hết Chủ đề 1, 2, 3 để mở.")).toBeVisible();
});

test("a full paper scores 10, shows the time, and wins the badge and a gold block once", async ({ page }) => {
  await openFresh(page);
  await masterAll(page);
  await page.getByRole("button", { name: "Bản đồ" }).click();
  await page.getByRole("region", { name: MID }).getByRole("button", { name: MID }).click();
  await expect(page.getByRole("heading", { name: /Đề 1/ })).toBeVisible();
  await doPaper(page, () => true);
  await expect(page.getByRole("heading", { name: "10 điểm" })).toBeVisible();
  await expect(page.getByText(`Con nhận huy hiệu ${MID} và 1 khối Vàng.`)).toBeVisible();
  await expect(page.getByText(/Thời gian làm bài: \d\d:\d\d/)).toBeVisible();
  await page.getByRole("button", { name: "Về nhà" }).last().click();
  await expect(page.getByRole("button", { name: /^Vàng/ })).toContainText("1");
  await page.getByRole("button", { name: "Phòng cúp" }).click();
  await expect(page.locator("li[data-earned='true']", { hasText: MID })).toBeVisible();
});

test("below 8 points there is no badge, and wrong questions show their solution", async ({ page }) => {
  await openFresh(page);
  await masterAll(page);
  await page.getByRole("button", { name: "Bản đồ" }).click();
  await page.getByRole("region", { name: MID }).getByRole("button", { name: MID }).click();
  await doPaper(page, (i) => i < 6); // the six choice questions: 3 points
  await expect(page.getByRole("heading", { name: "3 điểm" })).toBeVisible();
  await expect(page.getByText("Con cần 8 điểm để nhận huy hiệu. Ôn thêm rồi thử lại nhé!")).toBeVisible();
  const review = page.getByRole("list", { name: "Xem lại bài làm" });
  await review.getByText("Xem lời giải").first().click();
  await expect(review.locator("details[open] ol li").first()).toBeVisible();
  await page.getByRole("button", { name: "Về nhà" }).last().click();
  await page.getByRole("button", { name: "Phòng cúp" }).click();
  await expect(page.locator("li[data-earned='false']", { hasText: MID })).toBeVisible();
});

test("handing in with questions left asks first and can jump back to the first one", async ({ page }) => {
  await openFresh(page);
  await masterAll(page);
  await page.getByRole("button", { name: "Bản đồ" }).click();
  await page.getByRole("region", { name: MID }).getByRole("button", { name: MID }).click();
  await page.getByRole("button", { name: "Bắt đầu" }).click();
  await page.getByRole("button", { name: "Câu 11" }).click();
  await page.getByRole("button", { name: "Nộp bài" }).click();
  await expect(page.getByText("Còn 11 câu chưa làm. Con muốn làm tiếp hay nộp bài luôn?")).toBeVisible();
  await page.getByRole("button", { name: "Làm tiếp" }).click();
  const qs = await paperQuestions(page);
  await expect(page.getByTestId("paper-question")).toHaveAttribute("data-question-id", qs[0].id);
  await page.getByRole("button", { name: "Câu 11" }).click();
  await page.getByRole("button", { name: "Nộp bài" }).click();
  await page.getByRole("button", { name: "Nộp bài luôn" }).click();
  await expect(page.getByRole("heading", { name: "0 điểm" })).toBeVisible();
});

test("the end-of-semester challenge opens after topics 1–7 and has its own badge", async ({ page }) => {
  await openFresh(page);
  await masterAll(page, 3);
  await page.getByRole("button", { name: "Bản đồ" }).click();
  await expect(page.getByRole("region", { name: MID }).getByRole("button", { name: MID })).toBeEnabled();
  const gate = page.getByRole("region", { name: END });
  await expect(gate.getByRole("button", { name: END })).toBeDisabled();
  await expect(gate.getByText("Giỏi hết Chủ đề 1 đến 7 để mở.")).toBeVisible();

  await masterAll(page);
  await page.getByRole("button", { name: "Bản đồ" }).click();
  await page.getByRole("region", { name: END }).getByRole("button", { name: END }).click();
  await expect(page.getByRole("heading", { name: /cuối học kì 1 – Toán 2 – Đề 1/ })).toBeVisible();
  await doPaper(page, () => true, "end1-de-01");
  await expect(page.getByRole("heading", { name: "10 điểm" })).toBeVisible();
  await expect(page.getByText(`Con nhận huy hiệu ${END} và 1 khối Vàng.`)).toBeVisible();
  await page.getByRole("button", { name: "Về nhà" }).last().click();
  await page.getByRole("button", { name: "Phòng cúp" }).click();
  await expect(page.locator("li[data-earned='true']", { hasText: END })).toBeVisible();
  await expect(page.locator("li[data-earned='false']", { hasText: MID })).toBeVisible();
});

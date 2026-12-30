import { expect, test, type Page } from "@playwright/test";
import { openFresh, patchSave } from "./helpers";

async function openIsland(page: Page) {
  await expect(page.locator(".island-canvas[data-ready='true']")).toBeVisible();
}

/** Below the centre by a little, so the touch lands in the middle of a cell, not where four cells meet
 * (about a third of a cell's height at the starting zoom of 40 px per block). */
const CELL_MIDDLE_DY = 14;

async function tapCentre(page: Page, holdMs = 0) {
  const box = (await page.locator("canvas").boundingBox())!;
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2 + CELL_MIDDLE_DY);
  await page.mouse.down();
  if (holdMs) await page.waitForTimeout(holdMs);
  await page.mouse.up();
}

const grass = (page: Page) => page.getByRole("button", { name: /^Cỏ/ });

test("placing a block uses one from the hotbar and survives a reload", async ({ page }) => {
  await openFresh(page);
  await openIsland(page);
  await grass(page).click();
  await expect(grass(page)).toContainText("10");
  await tapCentre(page);
  await expect(page.getByText("1 khối trên đảo")).toBeVisible();
  await expect(grass(page)).toContainText("9");
  await page.reload();
  await openIsland(page);
  await expect(page.getByText("1 khối trên đảo")).toBeVisible();
});

test("long press removes a block and undo puts it back", async ({ page }) => {
  await openFresh(page);
  await openIsland(page);
  await grass(page).click();
  await tapCentre(page);
  await expect(page.getByText("1 khối trên đảo")).toBeVisible();
  await tapCentre(page, 650);
  await expect(page.getByText("0 khối trên đảo")).toBeVisible();
  await expect(grass(page)).toContainText("10");
  await page.getByRole("button", { name: "Hoàn tác" }).click();
  await expect(page.getByText("1 khối trên đảo")).toBeVisible();
  await expect(grass(page)).toContainText("9");
});

test("undo takes back every block he built, even after he switched block type", async ({ page }) => {
  const dirt = page.getByRole("button", { name: /^Đất/ });
  await openFresh(page);
  await openIsland(page);
  await grass(page).click();
  await tapCentre(page);
  await expect(page.getByText("1 khối trên đảo")).toBeVisible();
  await dirt.click();
  await tapCentre(page);
  await expect(page.getByText("2 khối trên đảo")).toBeVisible();
  const undo = page.getByRole("button", { name: "Hoàn tác" });
  await undo.click();
  await expect(page.getByText("1 khối trên đảo")).toBeVisible();
  await undo.click();
  await expect(page.getByText("0 khối trên đảo")).toBeVisible();
  await expect(grass(page)).toContainText("10");
  await expect(dirt).toContainText("10");
});

test("undo still takes back his blocks after he visits another page", async ({ page }) => {
  await openFresh(page);
  await openIsland(page);
  await grass(page).click();
  await tapCentre(page);
  await expect(page.getByText("1 khối trên đảo")).toBeVisible();
  await page.getByRole("button", { name: "Bản đồ" }).click();
  await page.getByRole("button", { name: "Về nhà" }).click();
  await openIsland(page);
  await page.getByRole("button", { name: "Hoàn tác" }).click();
  await expect(page.getByText("0 khối trên đảo")).toBeVisible();
  await expect(grass(page)).toContainText("10");
});

test("with no blocks of a type he is told to learn for more", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, inventory: { grass: 0, dirt: 0, wood: 0 } }));
  await openIsland(page);
  await grass(page).click();
  await tapCentre(page);
  await expect(page.getByText(/Hết khối Cỏ/)).toBeVisible();
  await expect(page.getByText("0 khối trên đảo")).toBeVisible();
});

test("a fresh world opens on the start forest and a tap builds at the centre", async ({ page }) => {
  await openFresh(page);
  await openIsland(page);
  await expect(page.locator(".island-canvas")).toHaveAttribute("data-target", "0,0");
  await tapCentre(page);
  await expect(page.getByText("1 khối trên đảo")).toBeVisible();
});

test("one finger slides the view without placing a block", async ({ page }) => {
  await openFresh(page);
  await openIsland(page);
  const box = (await page.locator("canvas").boundingBox())!;
  const x = box.x + box.width / 2;
  const y = box.y + box.height / 2;
  await page.mouse.move(x, y);
  await page.mouse.down();
  for (let i = 1; i <= 10; i++) await page.mouse.move(x + 20 * i, y);
  await page.mouse.up();
  await expect(page.locator(".island-canvas")).not.toHaveAttribute("data-target", "0,0");
  await expect(page.getByText("0 khối trên đảo")).toBeVisible();
});

test("mastering a topic opens its area once", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, landPatches: ["start", "g2-math-cd01"], areasShown: ["start"] }));
  await openIsland(page);
  await expect(page.getByRole("status").filter({ hasText: "Mở vùng Đồi đá!" })).toBeVisible();
  await page.reload();
  await openIsland(page);
  await expect(page.getByText("Mở vùng Đồi đá!")).toHaveCount(0);
});

test("a tap on a cloud never builds out of sight; he is told the area is still under clouds", async ({ page }) => {
  await openFresh(page);
  await openIsland(page);
  const box = (await page.locator("canvas").boundingBox())!;
  // near the bottom-left corner the clouds over a locked area hang in front of the start forest's edge
  await page.mouse.click(box.x + 40, box.y + box.height - 60);
  await expect(page.getByText(/Vùng này còn mây phủ/)).toBeVisible();
  await expect(page.getByText("0 khối trên đảo")).toBeVisible();
});

test("Netlify's corner badge on the live site never covers the undo button", async ({ page }) => {
  await openFresh(page);
  await openIsland(page);
  // The badge Netlify's free plan adds to the live site: an iframe pinned to the bottom-right corner, 197 x 64 px.
  await page.evaluate(() => {
    const frame = document.createElement("iframe");
    frame.id = "nl-badge-frame";
    frame.style.cssText = "position:fixed;right:0;bottom:0;width:197px;height:64px;border:0;z-index:2147483645";
    document.body.appendChild(frame);
  });
  const badge = (await page.locator("#nl-badge-frame").boundingBox())!;
  const undo = (await page.getByRole("button", { name: "Hoàn tác" }).boundingBox())!;
  expect(undo.y + undo.height).toBeLessThanOrEqual(badge.y);
});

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

test("with no blocks of a type he is told to learn for more", async ({ page }) => {
  await openFresh(page);
  await patchSave(page, (s) => ({ ...s, inventory: { grass: 0, dirt: 0, wood: 0 } }));
  await openIsland(page);
  await grass(page).click();
  await tapCentre(page);
  await expect(page.getByText(/Hết khối Cỏ/)).toBeVisible();
  await expect(page.getByText("0 khối trên đảo")).toBeVisible();
});

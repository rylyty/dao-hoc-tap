import { expect, test } from "@playwright/test";

const PREVIEW = "http://localhost:4174/";
/** Installing precaches the whole content package (~8,600 files for all 75 lessons) before the worker takes over;
 * headless WebKit caches about 35 files a second from the preview server, so this takes about 4½ minutes. */
const INSTALL_TIMEOUT_MS = 420_000;

test("after one visit the app opens the island and a lesson with no network", async ({ page, context }) => {
  test.setTimeout(INSTALL_TIMEOUT_MS);
  await page.goto(PREVIEW);
  await expect(page.getByRole("button", { name: /Học/ })).toBeVisible();
  // the service worker installs in the background and precaches every file
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => undefined));
  await page.waitForFunction(async () => {
    for (const key of await caches.keys()) {
      const cache = await caches.open(key);
      if (await cache.match(new URL("content/grade2/math/pools/b01-L1.json", location.href).href, { ignoreSearch: true })) return true;
    }
    return false;
  }, null, { timeout: 120_000 });

  await context.setOffline(true);
  await page.reload();
  await expect(page.locator(".island-canvas[data-ready='true']")).toBeVisible({ timeout: 30_000 });
  await page.getByRole("button", { name: "Học ▶" }).click();
  await expect(page.getByTestId("question")).toBeVisible({ timeout: 30_000 });
  await expect(page.locator(".prompt-text")).toBeVisible();
  // level-1 questions always have a picture: it must come from the offline cache too
  const picture = page.locator(".prompt-image").first();
  await expect(picture).toBeVisible();
  await expect.poll(() => picture.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0)).toBe(true);
});

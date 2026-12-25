import { defineConfig, devices } from "@playwright/test";

/** iPad 11th gen in portrait (820×1180), WebKit like Safari. Content package must be built: npm run content. */
export default defineConfig({
  testDir: "e2e",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [["list"]],
  use: {
    baseURL: "http://localhost:4173",
    ...devices["iPad (gen 7)"],
    viewport: { width: 820, height: 1180 },
    browserName: "webkit",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: "npx vite --port 4173 --strictPort",
      url: "http://localhost:4173",
      reuseExistingServer: true,
      timeout: 60_000,
    },
    {
      // the offline test needs the production build: the service worker only exists there
      command: "npx vite build && npx vite preview --port 4174 --strictPort",
      url: "http://localhost:4174",
      reuseExistingServer: true,
      timeout: 180_000,
    },
  ],
});

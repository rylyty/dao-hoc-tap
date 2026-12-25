/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { VitePWA } from "vite-plugin-pwa";

/** Largest single file the service worker precaches (the 3D bundle is the biggest). */
const MAX_PRECACHE_BYTES = 6 * 1024 * 1024;

export default defineConfig({
  // e.g. BASE_PATH=/dao-hoc-tap/ when hosted in a sub-folder (GitHub Pages project site)
  base: process.env.BASE_PATH ?? "/",
  plugins: [
    react(),
    VitePWA({
      registerType: "autoUpdate",
      injectRegister: "auto",
      includeAssets: ["icons/icon.svg", "icons/icon-180.png"],
      manifest: {
        name: "Đảo Học Tập",
        short_name: "Đảo Học Tập",
        description: "Học Toán 2, kiếm khối và xây hòn đảo của con.",
        lang: "vi",
        start_url: ".",
        scope: ".",
        display: "standalone",
        orientation: "any",
        background_color: "#9fdcff",
        theme_color: "#6cc3f5",
        icons: [
          { src: "icons/icon-192.png", sizes: "192x192", type: "image/png" },
          { src: "icons/icon-512.png", sizes: "512x512", type: "image/png" },
          { src: "icons/icon-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
        ],
      },
      workbox: {
        // the whole app and every lesson, paper and picture, so it works with no network after one visit
        globPatterns: ["**/*.{js,css,html,woff,woff2,png,svg,json,webmanifest}"],
        maximumFileSizeToCacheInBytes: MAX_PRECACHE_BYTES,
        navigateFallback: "index.html",
        cleanupOutdatedCaches: true,
      },
    }),
  ],
  test: {
    include: ["src/**/*.test.ts", "src/**/*.test.tsx"],
    environment: "node",
  },
});

import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: ".",
  timeout: 30_000,
  retries: 0,
  workers: 1,
  use: {
    baseURL: process.env.FTMS_FRONTEND_URL ?? "http://localhost:5173",
    trace: "retain-on-failure",
  },
  reporter: [["list"]],
});

import { defineConfig, devices } from '@playwright/test';

// Tests the production build, served under the same /Boop/ base path as GitHub Pages.
// Set BOOP_E2E_URL to test a deployed site instead (e.g. https://evrenphoenix.github.io/Boop/).
const deployed = process.env.BOOP_E2E_URL;
const executablePath = process.env.PLAYWRIGHT_CHROMIUM_PATH || undefined;

export default defineConfig({
  testDir: 'e2e',
  timeout: 90_000,
  expect: { timeout: 30_000 },
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? 'github' : 'list',
  use: {
    baseURL: deployed ?? 'http://localhost:4173/Boop/',
    launchOptions: { executablePath },
  },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'], launchOptions: { executablePath } } },
    { name: 'mobile', use: { ...devices['Pixel 7'], launchOptions: { executablePath } } },
  ],
  webServer: deployed
    ? undefined
    : { command: 'npx vite preview --port 4173 --strictPort', url: 'http://localhost:4173/Boop/', reuseExistingServer: !process.env.CI },
});

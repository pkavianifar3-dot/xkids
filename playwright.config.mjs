import { defineConfig } from '@playwright/test';

const liveUrl = process.env.PLAYWRIGHT_BASE_URL;
const localUrl = 'http://127.0.0.1:4173';

export default defineConfig({
  testDir: './tests',
  reporter: 'line',
  retries: process.env.CI ? 1 : 0,
  use: {
    browserName: 'chromium',
    channel: process.env.PLAYWRIGHT_CHANNEL || undefined,
    baseURL: liveUrl || localUrl,
    trace: 'retain-on-failure',
  },
  webServer: liveUrl ? undefined : {
    command: 'python tools/serve-site.py',
    url: localUrl,
    reuseExistingServer: false,
  },
});

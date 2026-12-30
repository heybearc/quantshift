import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './v2/apps/web/tests',
  // *.test.mjs files are node:test suites that import TypeScript; run them with `npm run test:node`.
  testIgnore: '**/*.test.mjs',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: 1,
  reporter: 'list',
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:3001',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
});

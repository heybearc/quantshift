import { test, expect } from '@playwright/test';

test('live Labs polls a scaled Coinbase USD universe and stays off the broker path', async ({ page }) => {
  await page.goto('/labs?run=live');
  await expect(page.getByTestId('run-source')).toContainText('Live Coinbase public feed');
  await expect(page.getByTestId('run-source')).toContainText('USD pairs');
  await expect(page.getByTestId('run-source')).toContainText('No broker');
  await expect
    .poll(async () => {
      const source = await page.getByTestId('run-source').innerText();
      const match = source.match(/(\d+) USD pairs/);
      return match ? Number(match[1]) : 0;
    }, { timeout: 20000 })
    .toBeGreaterThan(8);
  const source = await page.getByTestId('run-source').innerText();
  const match = source.match(/(\d+) USD pairs/);
  expect(Number(match?.[1])).toBeLessThanOrEqual(100);
});

test('recorded Coinbase tape stays on the original eight pairs', async ({ page }) => {
  await page.goto('/labs?run=paper');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape');
  await expect(page.getByTestId('run-source')).toContainText('8 USD pairs');
  await expect(page.getByTestId('run-source')).toContainText('No broker');
});

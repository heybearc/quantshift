import { test, expect } from '@playwright/test';

test('labs opens on live Coinbase public paper feed', async ({ page }) => {
  await page.goto('/labs');
  await expect(page.getByTestId('run-source')).toContainText('Live Coinbase public feed');
  await expect(page.getByTestId('run-source')).toContainText('USD pairs');
  await expect(page.getByTestId('run-source')).toContainText('No broker');
  await expect(page.getByLabel('Run')).toHaveValue('live');
  await expect(page.getByText('BTC-USD').first()).toBeVisible();
});

test('live BTC hold fills on a later public quote', async ({ page, request }) => {
  await expect
    .poll(async () => {
      const response = await request.get('/api/labs/live');
      if (!response.ok()) return '';
      const payload = await response.json();
      return payload.runs?.live_btc?.positions?.[0]?.qty || '';
    }, { timeout: 45000 })
    .toBe('0.0100');
  await page.goto('/labs?run=live_btc');
  await expect(page.getByTestId('run-source')).toContainText('BTC hold baseline');
  await expect
    .poll(async () => {
      const source = await page.getByTestId('run-source').innerText();
      const match = source.match(/(\d+) USD pairs/);
      return match ? Number(match[1]) : 0;
    }, { timeout: 45000 })
    .toBeGreaterThan(8);
  await expect(page.getByTestId('ledger-position')).toContainText('0.01', { timeout: 25000 });
  await expect(page.getByRole('cell', { name: '0.0100' })).toBeVisible({ timeout: 25000 });
});

test('recorded Coinbase tape remains available and labeled', async ({ page }) => {
  await page.goto('/labs?run=paper');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape');
  await expect(page.getByLabel('Run')).toHaveValue('paper');
});

import { test, expect } from '@playwright/test';

test('labs can open the live Coinbase discovery screen', async ({ page }) => {
  await page.goto('/labs?run=live_discover');
  await expect(page.getByTestId('run-source')).toContainText('discovery screen');
  await expect(page.getByTestId('run-source')).toContainText('Live Coinbase public feed');
  await expect(page.getByTestId('run-source')).toContainText('No broker');
  await expect(page.getByLabel('Run')).toHaveValue('live_discover');
});

test('recorded Coinbase discovery stays labeled and off TEST-USD', async ({ page }) => {
  await page.goto('/labs?run=paper_discover');
  await expect(page.getByTestId('run-source')).toContainText('discovery screen');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape');
  await expect(page.getByTestId('run-source')).toContainText('No broker');
  await expect(page.getByLabel('Run')).toHaveValue('paper_discover');
  await expect(page.getByText('BTC-USD').first()).toBeVisible();
});

import { test, expect } from '@playwright/test';

test('live discovery stays simulation-only and off the broker path', async ({ page }) => {
  await page.goto('/labs?run=live_discover');
  await expect(page.getByTestId('run-source')).toContainText('Live Coinbase public feed · discovery screen');
  await expect(page.getByTestId('run-source')).toContainText('No broker');
  await expect(page.getByLabel('Run')).toHaveValue('live_discover');
  await expect(page.getByText('BTC-USD').first()).toBeVisible();
});

test('recorded discovery and recorded cash load without waiting on a live poll', async ({ page }) => {
  await page.goto('/labs?run=paper_discover');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape · discovery screen');
  await expect(page.getByLabel('Run')).toHaveValue('paper_discover');

  await page.goto('/labs?run=paper');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape');
  await expect(page.getByLabel('Run')).toHaveValue('paper');
});

test('constructed role seek stays on event 5 after the live feed merges', async ({ page }) => {
  await page.goto('/labs?run=coinbase&cursor=10');
  await expect(page.getByTestId('replay-event')).toHaveText('event 10/10');
  await page.getByRole('button', { name: /Portfolio manager/ }).click();
  await expect(page.getByTestId('replay-event')).toHaveText('event 8/10');
  await page.getByRole('button', { name: /Journal/ }).click();
  await expect(page.getByTestId('replay-event')).toHaveText('event 5/10');
  await expect(page.getByTestId('ledger-equity')).toHaveText('$9,997.00');
  await page.waitForTimeout(2500);
  await expect(page.getByTestId('replay-event')).toHaveText('event 5/10');
  await expect(page.getByTestId('ledger-net')).toHaveText('−$3.00');
});

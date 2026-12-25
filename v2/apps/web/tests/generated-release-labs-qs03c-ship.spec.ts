import { test, expect } from '@playwright/test';

test('QS-03C role buttons seek the constructed coinbase ledger', async ({ page }) => {
  await page.goto('/labs?run=coinbase&cursor=10');
  await expect(page.getByTestId('replay-event')).toHaveText('event 10/10');

  await page.getByRole('button', { name: /Market scanner/ }).click();
  await expect(page.getByTestId('replay-event')).toHaveText('event 9/10');
  await expect(page.getByRole('button', { name: /Market scanner/ })).toHaveAttribute('aria-pressed', 'true');

  await page.goto('/labs?run=coinbase&cursor=10');
  await page.getByRole('button', { name: /Portfolio manager/ }).click();
  await expect(page.getByTestId('replay-event')).toHaveText('event 8/10');

  await page.getByRole('button', { name: /Journal/ }).click();
  await expect(page.getByTestId('replay-event')).toHaveText('event 5/10');

  await page.goto('/labs?run=coinbase&cursor=10');
  await page.getByRole('button', { name: /Journal/ }).click();
  await expect(page.getByTestId('replay-event')).toHaveText('event 10/10');
  await expect(page.getByTestId('ledger-equity')).toBeVisible();
});

test('QS-03C researcher and backtester stay idle without replay data', async ({ page }) => {
  await page.goto('/labs?run=coinbase&cursor=5');
  await expect(page.getByRole('button', { name: /Researcher/ })).toContainText('No replay data');
  await expect(page.getByRole('button', { name: /Researcher/ })).toContainText('No recorded event');
  await expect(page.getByRole('button', { name: /Backtester/ })).toContainText('No replay data');
  await expect(page.getByRole('button', { name: /Backtester/ })).toContainText('No recorded event');
  await expect(page.getByRole('button', { name: /Risk monitor/ })).toContainText('No recorded event');
});

test('QS-03C engine baseline stays labeled, simulation-only, and broker-closed', async ({ page, request }) => {
  const response = await request.get('/api/labs/engine');
  expect(response.ok()).toBeTruthy();
  const body = await response.json();
  expect(body.runs).toBe(2000);
  expect(body.broker).toBe(false);
  expect(body.simulation).toBe(true);
  expect(body.median_ms).toBeGreaterThan(0);
  expect(body.p95_ms).toBeGreaterThan(0);

  await page.goto('/labs?run=coinbase&cursor=5');
  await expect(page.getByTestId('engine-performance')).toBeVisible();
  await expect(page.getByTestId('engine-runs')).toHaveText('2000', { timeout: 60000 });
  await expect(page.getByTestId('engine-p95')).toContainText('ms');
  await expect(page.getByText('labeled container timings · simulation only')).toBeVisible();
});

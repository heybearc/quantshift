import { test, expect } from '@playwright/test';

test('QS-03C roles seek recorded events and engine panel shows labeled timings', async ({ page }) => {
  await page.goto('/labs?run=coinbase&cursor=5');
  await expect(page.getByTestId('ledger-equity')).toHaveText('$9,997.00');
  await expect(page.getByRole('button', { name: /Journal/ })).toBeVisible();
  await page.getByRole('button', { name: /Market scanner/ }).click();
  await expect(page.getByText(/event \d+\//)).toBeVisible();
  await expect(page.getByTestId('engine-performance')).toBeVisible();
  await expect(page.getByTestId('engine-runs')).toHaveText('2000', { timeout: 60000 });
  await expect(page.getByTestId('engine-median')).toContainText('ms');
  await expect(page.getByLabel('Playback speed')).toHaveValue('1');
  await page.getByRole('button', { name: 'Reduce motion' }).click();
  await expect(page.getByRole('button', { name: 'Enable motion' })).toBeVisible();
});

test('QS-03C keyboard and speed stay on the constructed coinbase ledger', async ({ page }) => {
  await page.goto('/labs?run=coinbase&cursor=5');
  await page.getByRole('button', { name: 'Replay', exact: true }).click();
  await page.getByRole('button', { name: 'Pause', exact: true }).click();
  await page.keyboard.press('ArrowLeft');
  await expect(page.getByTestId('replay-event')).toHaveText('event 4/10');
  await page.keyboard.press('ArrowRight');
  await expect(page.getByTestId('replay-event')).toHaveText('event 5/10');
  await page.getByLabel('Playback speed').selectOption('2');
  await expect(page.getByLabel('Playback speed')).toHaveValue('2');
  await expect(page.getByTestId('ledger-net')).toHaveText('−$3.00');
});

test('QS-03C terminal remains usable at a 390px viewport', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/labs?run=coinbase&cursor=5');
  await expect(page.getByTestId('ledger-equity')).toHaveText('$9,997.00');
  await expect(page.getByRole('button', { name: 'Replay', exact: true })).toBeVisible();
  await expect(page.getByTestId('engine-performance')).toBeVisible();
});

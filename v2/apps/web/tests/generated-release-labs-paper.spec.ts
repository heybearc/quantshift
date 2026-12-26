import { test, expect } from '@playwright/test';

test('recorded Coinbase paper tape stays labeled and off TEST-USD', async ({ page }) => {
  await page.goto('/labs?run=paper');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape');
  await expect(page.getByTestId('run-source')).toContainText('No broker');
  await expect(page.getByLabel('Run')).toHaveValue('paper');
  await expect(page.getByText('BTC-USD').first()).toBeVisible();
});

test('paper BTC hold marks a real recorded fill', async ({ page }) => {
  await page.goto('/labs?run=paper_btc');
  await expect(page.getByTestId('run-source')).toContainText('BTC hold baseline');
  await expect(page.getByTestId('ledger-position')).toContainText('0.01');
  await expect(page.getByRole('cell', { name: '0.0100' })).toBeVisible();
});

test('constructed coinbase fixture remains available and labeled', async ({ page }) => {
  await page.goto('/labs?run=paper&cursor=5');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape');
  await expect(page.getByTestId('run-source')).not.toContainText('Constructed fixture');
  await expect(page.getByTestId('ledger-equity')).toHaveText('$10,000.00');
  await expect(page.getByTestId('ledger-net')).toHaveText('$0.00');
});

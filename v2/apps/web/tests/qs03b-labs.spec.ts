import { test, expect } from '@playwright/test';

test('coinbase event 5 shows marked equity, not cash-only net', async ({ page }) => {
  await page.goto('/labs?run=paper&cursor=5');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape');
  await expect(page.getByTestId('ledger-cash')).toHaveText('$10,000.00');
  await expect(page.getByTestId('ledger-equity')).toHaveText('$10,000.00');
  await expect(page.getByTestId('ledger-net')).toHaveText('$0.00');
  await expect(page.getByText('Future results stay hidden until the cursor reaches them.')).toBeVisible();
});

test('journal ledger reconciles cash and holdings at event 5', async ({ page }) => {
  await page.goto('/labs/journal?run=paper&cursor=5');
  await expect(page.getByRole('heading', { name: 'Journal / Ledger', level: 1 })).toBeVisible();
  await expect(page.getByTestId('journal-equation')).toHaveText('$10,000.00 + $0.00 = $10,000.00');
  await expect(page.getByText('Reconciled').first()).toBeVisible();
});

test('observation mode uses the same event 5 ledger and can exit', async ({ page }) => {
  await page.goto('/labs/observe?run=paper&cursor=5');
  await expect(page.getByText('Observation mode')).toBeVisible();
  await expect(page.getByTestId('observe-equity')).toHaveText('$10,000.00');
  await expect(page.getByTestId('observe-net')).toHaveText('$0.00');
  await page.getByRole('link', { name: 'Exit to Terminal' }).click();
  await expect(page.getByTestId('ledger-equity')).toHaveText('$10,000.00');
});

test('rewind from the end of coinbase restores event 5 marks', async ({ page }) => {
  await page.goto('/labs?run=paper&cursor=10');
  await expect(page.getByTestId('ledger-equity')).toHaveText('$10,000.00');
  await page.getByRole('button', { name: 'Reset' }).click();
  await expect(page.getByText('event 0/')).toBeVisible();
  await page.goto('/labs?run=paper&cursor=5');
  await expect(page.getByTestId('ledger-net')).toHaveText('$0.00');
});

test('terminal metrics open journal with replay context intact', async ({ page }) => {
  await page.goto('/labs?run=paper&cursor=5');
  await page.getByTestId('ledger-equity').click();
  await expect(page).toHaveURL(/\/labs\/journal\?run=paper&cursor=5/);
  await expect(page.getByTestId('journal-equation')).toBeVisible();
});

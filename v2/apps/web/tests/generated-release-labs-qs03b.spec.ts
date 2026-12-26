import { test, expect } from '@playwright/test';

test('QS-03B coinbase event 5 marks cash plus holdings as equity', async ({ page }) => {
  await page.goto('/labs?run=paper&cursor=5');
  await expect(page.getByTestId('run-source')).toContainText('Recorded Coinbase public tape');
  await expect(page.getByTestId('ledger-cash')).toHaveText('$10,000.00');
  await expect(page.getByTestId('ledger-equity')).toHaveText('$10,000.00');
  await expect(page.getByTestId('ledger-net')).toHaveText('$0.00');
  await expect(page.getByText('Future results stay hidden until the cursor reaches them.')).toBeVisible();
});

test('QS-03B journal and observation share the event 5 ledger', async ({ page }) => {
  await page.goto('/labs/journal?run=paper&cursor=5');
  await expect(page.getByRole('heading', { name: 'Journal / Ledger', level: 1 })).toBeVisible();
  await expect(page.getByTestId('journal-equation')).toHaveText('$10,000.00 + $0.00 = $10,000.00');
  await page.goto('/labs/observe?run=paper&cursor=5');
  await expect(page.getByText('Observation mode')).toBeVisible();
  await expect(page.getByTestId('observe-equity')).toHaveText('$10,000.00');
  await expect(page.getByTestId('observe-net')).toHaveText('$0.00');
  await page.getByRole('link', { name: 'Exit to Terminal' }).click();
  await expect(page.getByTestId('ledger-equity')).toHaveText('$10,000.00');
});

test('QS-03B rewind keeps cursor-scoped marks and journal drill-down', async ({ page }) => {
  await page.goto('/labs?run=paper&cursor=10');
  await expect(page.getByTestId('ledger-equity')).toHaveText('$10,000.00');
  await page.goto('/labs?run=paper&cursor=5');
  await expect(page.getByTestId('ledger-net')).toHaveText('$0.00');
  await page.getByTestId('ledger-equity').click();
  await expect(page).toHaveURL(/\/labs\/journal\?run=paper&cursor=5/);
  await expect(page.getByTestId('journal-equation')).toBeVisible();
});

import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Generated for the dashboard performance table.
 * Total P&L is closed trades plus the open book, and each book is listed.
 */

test('the dashboard shows closed and open results for each book', async ({ page }) => {
  await login(page);
  await page.goto('/dashboard');
  await expect(page.getByText('Closed trades + open book')).toBeVisible();
  await expect(page.getByRole('cell', { name: 'Equity', exact: true })).toBeVisible();
  await expect(page.getByRole('cell', { name: 'Crypto', exact: true })).toBeVisible();
  await expect(page.getByRole('cell', { name: 'Kraken', exact: true })).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'From start' }).first()).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'Closed' }).first()).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'Open' }).first()).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'Result' }).first()).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'Est. cost' }).first()).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'After cost' }).first()).toBeVisible();
});

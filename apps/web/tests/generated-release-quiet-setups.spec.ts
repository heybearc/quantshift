import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Quiet hour now names why the washout and the Kraken band snap stayed flat,
 * beside the volatility-break squeeze.
 */

test('quiet hour reports washout and band snap beside the squeeze', async ({ page }) => {
  await login(page);

  const response = await page.request.get('/api/bot/quiet-hour');
  expect(response.status()).toBe(200);
  const body = await response.json();
  expect(Array.isArray(body.books)).toBe(true);
  for (const book of body.books) {
    expect(['quantshift-crypto', 'quantshift-kraken']).toContain(book.botName);
    expect(book.noWashout).toEqual(expect.any(Number));
    expect(book.noBand).toEqual(expect.any(Number));
  }

  await page.goto('/dashboard');
  if (body.books.length > 0) {
    await expect(page.getByText('Quiet hour')).toBeVisible();
    await expect(page.getByText('No washout:').first()).toBeVisible();
    await expect(page.getByText('No band snap:').first()).toBeVisible();
  }
});

import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Quiet hour now explains why the house setups stayed flat.
 * The AI house book still trades paper beside the rule books and does not
 * change the house gate after the slower crypto rails.
 */

test('quiet hour explains the house setups and the AI book stays paper', async ({ page }) => {
  await login(page);

  const quiet = await page.request.get('/api/bot/quiet-hour');
  expect(quiet.status()).toBe(200);
  const quietBody = await quiet.json();
  expect(Array.isArray(quietBody.books)).toBe(true);
  for (const book of quietBody.books) {
    expect(['quantshift-crypto', 'quantshift-kraken']).toContain(book.botName);
    expect(book.noWashout).toEqual(expect.any(Number));
    expect(book.noBand).toEqual(expect.any(Number));
  }

  await page.goto('/dashboard');
  if (quietBody.books.length > 0) {
    await expect(page.getByText('Quiet hour')).toBeVisible();
    await expect(
      page.getByText('Why the house setups stayed flat. A washout, a volatility break, and a Kraken band snap still have to finish their own bar.'),
    ).toBeVisible();
    await expect(page.getByText('No washout:').first()).toBeVisible();
    await expect(page.getByText('No band snap:').first()).toBeVisible();
  }

  const evaluation = await page.request.get('/api/bot/evaluation');
  expect(evaluation.status()).toBe(200);
  const body = await evaluation.json();
  expect(body.ai.role).toBe('paper-book');
  expect(body.ai.note).toContain('does not spend house cash');
  expect(body.gate.winRateIsDiagnostic).toBe(true);

  await page.goto('/evaluation');
  await expect(page.getByRole('heading', { name: 'AI house book' })).toBeVisible();
  await expect(page.getByText('Does not change the house gate')).toBeVisible();
  await expect(page.getByText('Live capital stays off.')).toBeVisible();
});

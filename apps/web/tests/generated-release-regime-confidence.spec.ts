import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Generated for the regime confidence lookup.
 * A skipped class used to be treated as a column index, which crashed the
 * reading or reported another class's probability.
 */

test.describe('Regime confidence stays a probability', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('equity confidence is between 0 and 1 and monitoring shows that percent', async ({ page }) => {
    const response = await page.request.get('/api/bot/regime?bot=quantshift-equity');
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.confidence).toEqual(expect.any(Number));
    expect(body.confidence).toBeGreaterThanOrEqual(0);
    expect(body.confidence).toBeLessThanOrEqual(1);

    const shown = `${(body.confidence * 100).toFixed(1)}%`;
    await page.goto('/monitoring');
    await expect(page.getByText('Market Regime')).toBeVisible();
    await expect(page.getByText('Confidence').first()).toBeVisible();
    await expect(page.getByText(shown).first()).toBeVisible();
  });
});

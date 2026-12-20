import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Generated for the Kraken book: shorts stay shorts, and a take-profit is stored.
 * The positions page has to show the side and the target.
 */

test.describe('Kraken position side and take profit', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('a short keeps its side and a target on the other side of the entry', async ({ page }) => {
    const response = await page.request.get('/api/bot/positions');
    expect(response.status()).toBe(200);
    const body = await response.json();
    const positions = body.positions as Array<{
      side: string;
      entryPrice: number;
      stopLoss: number | null;
      takeProfit: number | null;
      botName: string;
    }>;
    expect(Array.isArray(positions)).toBe(true);
    for (const position of positions) {
      expect(['long', 'short']).toContain(position.side);
    }

    const shorts = positions.filter((position) => position.side === 'short');
    const houseShorts = shorts.filter((position) => !position.botName.startsWith('quantshift-ai-'));
    for (const position of houseShorts) {
      expect(position.takeProfit).toEqual(expect.any(Number));
      expect(position.stopLoss).toEqual(expect.any(Number));
      expect(position.stopLoss).toBeGreaterThan(position.entryPrice);
      expect(position.takeProfit).toBeLessThan(position.entryPrice);
    }

    await page.goto('/positions');
    if (positions.length === 0) {
      await expect(page.getByRole('heading', { name: 'No Active Positions' })).toBeVisible();
    } else {
      await expect(page.getByRole('columnheader', { name: 'Side' })).toBeVisible();
      await expect(page.getByRole('columnheader', { name: 'Take profit' })).toBeVisible();
    }
    if (shorts.length > 0) {
      await expect(page.getByText('Short').first()).toBeVisible();
    }
    if (positions.some((position) => position.botName.includes('kraken') && !position.botName.includes('sprint') && !position.botName.startsWith('quantshift-ai-'))) {
      await expect(page.getByText('Kraken').first()).toBeVisible();
    }
  });
});

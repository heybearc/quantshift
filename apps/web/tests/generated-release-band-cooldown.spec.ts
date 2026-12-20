import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Generated for the snap cooldown.
 * A stop is recorded on the crypto books. The same side then waits
 * for price to close back through the middle. That wait lives in the bot.
 */

const REASONS = new Set([
  'band snap long',
  'band snap short',
  'paper stop',
  'paper take profit',
  'band snap time stop',
  'journal repair: no live position',
  'paper window reset 2026-11-06',
  'duplicate open during reset',
]);

test('snap stops stay on the crypto books', async ({ page }) => {
  await login(page);
  const response = await page.request.get('/api/bot/trades?books=house&limit=200');
  expect(response.status()).toBe(200);
  const trades = (await response.json()).trades as Array<{
    botName: string;
    strategy: string;
    entryReason: string | null;
    exitReason: string | null;
  }>;
  const snaps = trades.filter((trade) => trade.strategy === 'BandSnapSetup');
  expect(snaps.length).toBeGreaterThan(0);
  for (const trade of snaps) {
    const book = trade.botName.toLowerCase();
    expect(book.includes('crypto') || book.includes('kraken')).toBe(true);
    expect(book.includes('equity')).toBe(false);
    const reason = trade.exitReason || trade.entryReason || '';
    expect(REASONS.has(reason)).toBe(true);
  }
  expect(snaps.some((trade) => trade.exitReason === 'paper stop')).toBe(true);
});

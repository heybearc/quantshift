import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Generated for the volatility break.
 * Equity, Coinbase, and Kraken may name VolatilityBreakoutSetup.
 * Equity does not run the band snap.
 */

const CRYPTO_STRATEGIES = [
  'BollingerBounce',
  'RSIMeanReversion',
  'KeltnerChannelStrategy',
  'VWAPReversionStrategy',
  'BreakoutMomentum',
  'MACrossoverStrategy',
  'DonchianBreakoutStrategy',
  'StrategyOrchestrator',
  'TradeConfidentSetup',
  'VolatilityBreakoutSetup',
  'BandSnapSetup',
  'SprintBreakSetup',
];

test.describe('Volatility break on crypto and Kraken', () => {
  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('equity may use the volatility break and does not use the band snap', async ({ page }) => {
    const response = await page.request.get('/api/bot/strategy-performance');
    expect(response.status()).toBe(200);
    const rows = (await response.json()).strategies as Array<{ botName: string; strategyName: string }>;

    const equity = rows.filter((row) => row.botName.toLowerCase().includes('equity'));
    const crypto = rows.filter((row) => row.botName.toLowerCase().includes('crypto'));
    const kraken = rows.filter((row) => row.botName.toLowerCase().includes('kraken'));

    for (const row of equity) {
      expect([...CRYPTO_STRATEGIES.filter((name) => name !== 'BandSnapSetup' && name !== 'SprintBreakSetup'), 'Unknown']).toContain(
        row.strategyName,
      );
      expect(row.strategyName).not.toBe('BandSnapSetup');
    }
    for (const row of [...crypto, ...kraken]) {
      expect(CRYPTO_STRATEGIES).toContain(row.strategyName);
    }

    if (crypto[0]) {
      await page.goto('/performance');
      await expect(page.getByText(crypto[0].strategyName).first()).toBeVisible();
    }
  });
});

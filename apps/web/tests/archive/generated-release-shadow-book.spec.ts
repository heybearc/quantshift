import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Generated for the model shadow book.
 * It journals beside the house books and must not appear as a bot that can send orders.
 */

test('the shadow book is not a broker bot', async ({ page }) => {
  await login(page);

  const status = await page.request.get('/api/bot/status/all');
  expect(status.status()).toBe(200);
  const statusBody = await status.json();
  const names = (statusBody.bots as Array<{ botName: string }>).map((bot) => bot.botName);
  expect(names).toEqual(expect.arrayContaining([
    'quantshift-equity',
    'quantshift-crypto',
    'quantshift-kraken',
    'quantshift-kraken-sprint',
  ]));
  expect(names.filter((name) => name.toLowerCase().includes('shadow'))).toEqual([]);

  const metrics = await page.request.get('/api/bot/metrics');
  expect(metrics.status()).toBe(200);
  const metricsBody = await metrics.json();
  const books = Object.keys(metricsBody.books.byBot as Record<string, unknown>);
  expect(books.filter((name) => name.toLowerCase().includes('shadow'))).toEqual([]);
});

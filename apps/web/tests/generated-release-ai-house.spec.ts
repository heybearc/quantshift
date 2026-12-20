import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * The AI house book trades paper beside the rule books.
 * It does not spend house cash, and it does not change the house gate.
 */

test('the AI house book sits beside the rule books', async ({ page }) => {
  await login(page);

  const response = await page.request.get('/api/bot/evaluation');
  expect(response.status()).toBe(200);
  const body = await response.json();
  expect(body.ai.role).toBe('paper-book');
  expect(body.ai.note).toContain('does not spend house cash');
  expect(body.aiHouse.trades).toEqual(expect.any(Number));
  expect(body.gate.winRateIsDiagnostic).toBe(true);

  await page.goto('/dashboard');
  await expect(page.getByText('AI house', { exact: true })).toBeVisible();
  await expect(page.getByText('The model trades its own paper beside the rule books.')).toBeVisible();
  await expect(page.getByRole('cell', { name: 'AI Coinbase' })).toBeVisible();

  await page.goto('/evaluation');
  await expect(page.getByRole('heading', { name: 'AI house book' })).toBeVisible();
  await expect(page.getByText('Does not change the house gate')).toBeVisible();

  const houseTrades = await page.request.get('/api/bot/trades?books=house&limit=20');
  expect(houseTrades.status()).toBe(200);
  const houseBody = await houseTrades.json();
  expect(houseBody.trades.every((trade: { botName: string }) => !trade.botName.startsWith('quantshift-ai-'))).toBe(true);
});

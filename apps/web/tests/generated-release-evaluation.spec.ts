import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * The paper window is scored on expectancy after costs.
 * Win rate is diagnostic and never decides a pass.
 */

test('evaluation scores expectancy after costs and ignores win rate', async ({ page }) => {
  await login(page);

  const response = await page.request.get('/api/bot/evaluation');
  expect(response.status()).toBe(200);
  const body = await response.json();
  expect(body.gate.winRateIsDiagnostic).toBe(true);
  expect(body.house).toEqual(expect.objectContaining({
    trades: expect.any(Number),
    winRate: expect.any(Number),
  }));
  expect(body.window.from).toContain('2026-12-18');
  expect(body.costs.note).toContain('estimated fill cost');

  await page.goto('/evaluation');
  await expect(page.getByRole('heading', { name: 'Evaluation' })).toBeVisible();
  await expect(page.getByText('Win rate is shown and never decides a pass.')).toBeVisible();
  await expect(page.getByText('Diagnostic only')).toBeVisible();
});

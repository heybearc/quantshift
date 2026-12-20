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

  await page.goto('/dashboard');
  await expect(page.getByRole('navigation').getByRole('link', { name: 'Evaluation' })).toBeVisible();
  await page.getByRole('button', { name: 'Equity Bot' }).click();
  await expect(page.getByText('Expectancy', { exact: true })).toBeVisible({ timeout: 15000 });
  await expect(page.getByText('Per closed trade')).toBeVisible();

  await page.goto('/evaluation');
  await expect(page.getByRole('heading', { name: 'Evaluation' })).toBeVisible();
  await expect(page.getByText('Win rate is shown and never decides a pass.')).toBeVisible();
  await expect(page.getByText('Diagnostic only')).toBeVisible();
  await expect(page.getByText('After estimated costs').first()).toBeVisible();
  await expect(page.getByText('Live capital stays off.')).toBeVisible();
});

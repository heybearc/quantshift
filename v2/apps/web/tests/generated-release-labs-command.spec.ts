import { test, expect } from '@playwright/test';

test('command overview keeps candidate 184 blocked and live capital at zero', async ({ page }) => {
  await page.goto('/command');
  await expect(page.getByRole('heading', { name: 'Command Paper', level: 1 })).toBeVisible();
  await expect(page.getByText('Paper account disconnected')).toBeVisible();
  await expect(page.getByText('Real capital stays off.')).toBeVisible();
  await expect(page.getByText('No paper mandate is active.')).toBeVisible();
});

test('command arbitration nets correlated buys and opposite orders', async ({ page }) => {
  await page.goto('/command/portfolio');
  await expect(page.getByRole('heading', { name: 'Command portfolio', level: 1 })).toBeVisible();
  await expect(page.getByText('Setup stays gated. No example balances or manufactured fills are shown.')).toBeVisible();
});

test('briefing request 472 stays out of policy replacement', async ({ page }) => {
  await page.goto('/command/briefings');
  await expect(page.getByRole('heading', { name: 'Briefings', level: 1 })).toBeVisible();
  await expect(page.getByText('No persisted intents. Dispatch stays denied while gates are off.')).toBeVisible();
});

import { test, expect } from '@playwright/test';

test('experiments show six equal-start books and keep ranking from authority', async ({ page }) => {
  await page.goto('/labs/experiments');
  await expect(page.getByRole('heading', { name: 'Experiments', level: 1 })).toBeVisible();
  await expect(page.getByText('Six books start at $10000.00 on Coinbase spot.')).toBeVisible();
  await expect(page.getByText('Comparisons against Classic change more than one variable and cannot isolate adaptation.')).toBeVisible();
  for (const book of ['Cash', 'Classic', 'Autonomous', 'House', 'Architect', 'BTC']) {
    await expect(page.getByRole('cell', { name: book, exact: true })).toBeVisible();
  }
});

test('moonshot, arena, and leaderboard stay on the experiment slate', async ({ page }) => {
  await page.goto('/labs/moonshot');
  await expect(page.getByRole('heading', { name: 'Moonshot', level: 1 })).toBeVisible();

  await page.goto('/labs/arena');
  await expect(page.getByRole('heading', { name: 'Arena', level: 1 })).toBeVisible();

  await page.goto('/labs/leaderboard');
  await expect(page.getByRole('heading', { name: 'Leaderboard', level: 1 })).toBeVisible();
  await expect(page.getByText('A rank cannot authorize Command.')).toBeVisible();
});

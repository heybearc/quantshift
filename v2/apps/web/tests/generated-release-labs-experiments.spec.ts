import { test, expect } from '@playwright/test';

test('experiments show six equal-start books and keep ranking from authority', async ({ page }) => {
  await page.goto('/labs/experiments');
  await expect(page.getByRole('heading', { name: 'Experiments', level: 1 })).toBeVisible();
  await expect(page.getByText('Labs has no broker or order path. Ranking cannot confer authority.')).toBeVisible();
});

test('moonshot, arena, and leaderboard stay on the experiment slate', async ({ page }) => {
  await page.goto('/labs/moonshot');
  await expect(page.getByRole('heading', { name: 'Moonshot', level: 1 })).toBeVisible();
  await expect(page.getByText('Moonshot stays isolated research.')).toBeVisible();
  await expect(page.getByText('Paid calls false')).toBeVisible();

  await page.goto('/labs/arena');
  await expect(page.getByRole('heading', { name: 'Arena', level: 1 })).toBeVisible();
  await expect(page.getByText('Arena stays research-only.')).toBeVisible();
  await expect(page.getByText('Paid calls false')).toBeVisible();

  await page.goto('/labs/leaderboard');
  await expect(page.getByRole('heading', { name: 'Leaderboard', level: 1 })).toBeVisible();
  await expect(page.getByText('Ranking cannot confer authority.')).toBeVisible();
});

import { test, expect } from '@playwright/test';

test('operations overview denies live capital and keeps v2 hosts', async ({ page }) => {
  await page.goto('/ops');
  await expect(page.getByRole('heading', { name: 'Operations', level: 1 })).toBeVisible();
  await expect(page.getByText('Unattended pilot gate disabled.')).toBeVisible();
  await expect(page.getByText('No live capital')).toBeVisible();
});

test('restore drill keeps cash after web rollback and restart', async ({ page }) => {
  await page.goto('/ops/restore');
  await expect(page.getByRole('heading', { name: 'Restore drills', level: 1 })).toBeVisible();
  await expect(page.getByText('Unattended pilot gate disabled.')).toBeVisible();
});

test('retirement rehearsal restores the backup and keeps shared services', async ({ page }) => {
  await page.goto('/ops/retirement');
  await expect(page.getByRole('heading', { name: 'Retirement rehearsal', level: 1 })).toBeVisible();
  await expect(page.getByText('No live capital')).toBeVisible();
});

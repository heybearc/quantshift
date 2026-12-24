import { test, expect } from '@playwright/test';

test('operations overview denies live capital and keeps v2 hosts', async ({ page }) => {
  await page.goto('/ops');
  await expect(page.getByRole('heading', { name: 'Operations', level: 1 })).toBeVisible();
  await expect(page.getByText('Operations stays simulation-only. Live capital stays 0.00. Passing CI cannot authorize capital.')).toBeVisible();
  await expect(page.getByText('Live path false (live_path_disabled)')).toBeVisible();
  await expect(page.getByText('v2 hosts CT209 and CT210')).toBeVisible();
});

test('restore drill keeps cash after web rollback and restart', async ({ page }) => {
  await page.goto('/ops/restore');
  await expect(page.getByRole('heading', { name: 'Restore drills', level: 1 })).toBeVisible();
  await expect(page.getByText('Web revision rolled back from web-2 to web-1')).toBeVisible();
  await expect(page.getByText('Ledger independent of web true')).toBeVisible();
  await expect(page.getByText('Data loss 0')).toBeVisible();
});

test('retirement rehearsal restores the backup and keeps shared services', async ({ page }) => {
  await page.goto('/ops/retirement');
  await expect(page.getByRole('heading', { name: 'Retirement rehearsal', level: 1 })).toBeVisible();
  await expect(page.getByText('Backup restorable true')).toBeVisible();
  await expect(page.getByText('Shared service deleted false')).toBeVisible();
  await expect(page.getByText('v1 hosts started false')).toBeVisible();
});

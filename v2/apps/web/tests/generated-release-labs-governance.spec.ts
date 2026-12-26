import { test, expect } from '@playwright/test';

test('candidate 184 stays blocked while validation is pending', async ({ page }) => {
  await page.goto('/labs/candidates/184');
  await expect(page.getByRole('heading', { name: 'Candidate', level: 1 })).toBeVisible();
  await expect(page.getByText('No authorized version 184 in this workspace.')).toBeVisible();
});

test('governance keeps champion and challenger apart from live capital', async ({ page }) => {
  await page.goto('/governance');
  await expect(page.getByRole('heading', { name: 'Governance', level: 1 })).toBeVisible();
  await expect(page.getByText('A researcher cannot approve their own work. Rank does not grant a mandate.')).toBeVisible();
  await expect(page.getByText('No live capital')).toBeVisible();
});

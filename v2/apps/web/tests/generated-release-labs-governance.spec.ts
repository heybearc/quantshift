import { test, expect } from '@playwright/test';

test('candidate 184 stays blocked while validation is pending', async ({ page }) => {
  await page.goto('/labs/candidates/184');
  await expect(page.getByRole('heading', { name: 'Candidate 184', level: 1 })).toBeVisible();
  await expect(page.getByText('Validation insufficient_evidence.')).toBeVisible();
  await expect(page.getByText('Shadow false. Paper false. Live false. Command false.')).toBeVisible();
});

test('governance keeps champion and challenger apart from live capital', async ({ page }) => {
  await page.goto('/governance');
  await expect(page.getByRole('heading', { name: 'Governance', level: 1 })).toBeVisible();
  await expect(page.getByText('Live capital stays out of scope. Command cannot allocate to an unvalidated candidate.')).toBeVisible();
  await expect(page.getByText('Attractive sample cannot confer authority.')).toBeVisible();
});

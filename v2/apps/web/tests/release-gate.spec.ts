import { test, expect } from '@playwright/test';

test('labs terminal loads and can reset', async ({ page }) => {
  await page.goto('/labs');
  await expect(page.getByText('QuantShift')).toBeVisible();
  await expect(page.getByText('Labs')).toBeVisible();
  await page.getByRole('button', { name: 'Reset' }).click();
  await expect(page.getByText('event 0/')).toBeVisible();
});

test('version endpoint reports the Labs build', async ({ request }) => {
  const response = await request.get('/api/version');
  expect(response.ok()).toBeTruthy();
  const body = await response.json();
  expect(body.name).toBe('quantshift-v2');
  expect(body.mode).toBe('simulation');
  expect(body.version).toMatch(/^\d+\.\d+\.\d+$/);
});

test('command stays simulation-only', async ({ page }) => {
  await page.goto('/command');
  await expect(page.getByRole('heading', { name: 'Command Paper', level: 1 })).toBeVisible();
  await expect(page.getByText('Paper account disconnected')).toBeVisible();
  await expect(page.getByText('Real capital stays off.')).toBeVisible();
});

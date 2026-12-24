import { test, expect } from '@playwright/test';

test('command overview keeps candidate 184 blocked and live capital at zero', async ({ page }) => {
  await page.goto('/command');
  await expect(page.getByRole('heading', { name: 'Command', level: 1 })).toBeVisible();
  await expect(page.getByText('Command cannot allocate to an unvalidated candidate. Simulation only.')).toBeVisible();
  await expect(page.getByText('max live capital 0.00')).toBeVisible();
  await expect(page.getByText('Candidate 184 Command access false')).toBeVisible();
});

test('command arbitration nets correlated buys and opposite orders', async ({ page }) => {
  await page.goto('/command/portfolio');
  await expect(page.getByRole('heading', { name: 'Command portfolio', level: 1 })).toBeVisible();
  await expect(page.getByText('Correlated buys net to 12 buy')).toBeVisible();
  await expect(page.getByText('Opposite orders net to hold')).toBeVisible();
});

test('briefing request 472 stays out of policy replacement', async ({ page }) => {
  await page.goto('/command/briefings');
  await expect(page.getByRole('heading', { name: 'Briefings', level: 1 })).toBeVisible();
  await expect(page.getByText('Research request 472').or(page.getByRole('heading', { name: 'Briefing and request 472' }))).toBeVisible();
  await expect(page.getByText('Market conditions unknown')).toBeVisible();
  await expect(page.getByText('Policy replaced false')).toBeVisible();
});

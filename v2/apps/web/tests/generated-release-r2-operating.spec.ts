import { test, expect } from '@playwright/test';

test('overview hides paper cash while the account is disconnected', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Overview', level: 1 })).toBeVisible();
  await expect(page.getByText('Paper account disconnected').first()).toBeVisible();
  await expect(page.getByText('No paper balances are shown while the account is disconnected.')).toBeVisible();
  await expect(page.getByText('No live capital')).toBeVisible();
});

test('command paper stays disconnected with orders and real capital gated', async ({ page }) => {
  await page.goto('/command');
  await expect(page.getByRole('heading', { name: 'Command Paper', level: 1 })).toBeVisible();
  await expect(page.getByText('Paper account disconnected')).toBeVisible();
  await expect(page.getByText('Paper-order gate disabled')).toBeVisible();
  await expect(page.getByText('Real capital stays off.')).toBeVisible();
  await expect(page.getByText('Setup stays gated. No example balances or manufactured fills are shown.')).toBeVisible();
});

test('journal shows no manufactured broker fills', async ({ page }) => {
  await page.goto('/journal');
  await expect(page.getByRole('heading', { name: 'Journal', level: 1 })).toBeVisible();
  await expect(page.getByText('Replay cannot submit or replay orders. Order replay is false.')).toBeVisible();
  await expect(page.getByText('No broker journal entries. Paper account is disconnected or unused.')).toBeVisible();
});

test('onboarding stays gated and can create an isolated workspace', async ({ page }) => {
  await page.goto('/onboarding');
  await expect(page.getByRole('heading', { name: 'Onboarding', level: 1 })).toBeVisible();
  await expect(page.getByText('Customer access stays gated until a later approval.')).toBeVisible();
  await page.getByRole('button', { name: 'Create isolated workspace' }).click();
  await expect(page.getByText(/Customer access enabled: false/)).toBeVisible();
  await expect(page.getByText(/Paper account disconnected/)).toBeVisible();
});

test('labs research has no broker path and ranking grants no authority', async ({ page }) => {
  await page.goto('/labs/research');
  await expect(page.getByRole('heading', { name: 'Research notebook', level: 1 })).toBeVisible();
  await expect(page.getByText('Labs has no broker or order path. Ranking cannot confer authority.')).toBeVisible();
});

test('candidate 184 is not an authorized operating record', async ({ page }) => {
  await page.goto('/labs/candidates/184');
  await expect(page.getByRole('heading', { name: 'Candidate', level: 1 })).toBeVisible();
  await expect(page.getByText('No authorized version 184 in this workspace.')).toBeVisible();
  await expect(page.getByText('A researcher cannot approve their own work. Rank does not grant a mandate.')).toBeVisible();
});

test('operations keep the unattended pilot gated', async ({ page }) => {
  await page.goto('/ops');
  await expect(page.getByRole('heading', { name: 'Operations', level: 1 })).toBeVisible();
  await expect(page.getByText('Unattended pilot gate disabled.')).toBeVisible();
});

test('operating reads stay read-only and isolated by workspace', async ({ request }) => {
  const overview = await request.get('/api/operating/overview');
  expect(overview.ok()).toBeTruthy();
  const body = await overview.json();
  expect(body.read_only).toBeTruthy();
  expect(body.advanced).toBeFalsy();
  expect(body.paper.connected).toBeFalsy();
  expect(body.paper.cash).toBeFalsy();
  expect(body.demo).toBeFalsy();

  const isolated = await request.get('/api/operating/overview?workspace=ws-missing&actor=owner');
  expect(isolated.status()).toBe(403);

  const live = await request.get('/api/labs/live');
  expect(live.ok()).toBeTruthy();
  const liveBody = await live.json();
  expect(liveBody.read_only).toBeTruthy();
  expect(liveBody.advanced).toBeFalsy();
  expect(liveBody.broker).toBeFalsy();
});

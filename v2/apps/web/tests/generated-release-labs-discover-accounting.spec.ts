import { test, expect } from '@playwright/test';

type LabEvent = {
  kind?: string;
  side?: string;
  symbol?: string;
  price?: string;
};

type LabPosition = {
  symbol?: string;
  entry?: string;
};

type LabRun = {
  events?: LabEvent[];
  positions?: LabPosition[];
  pending?: Array<{ action?: string; symbol?: string }>;
};

function stackedBuys(run: LabRun): string[] {
  const stacked: string[] = [];
  let open: string | null = null;
  for (const event of run.events || []) {
    if (event.kind !== 'fill' || !event.symbol) continue;
    if (event.side === 'sell') {
      open = null;
      continue;
    }
    if (open) stacked.push(`${open} then ${event.symbol}`);
    open = event.symbol;
  }
  return stacked;
}

test('live discovery does not stack a second buy before the first fill closes', async ({ request }) => {
  const response = await request.get('/api/labs/live');
  expect(response.ok()).toBeTruthy();
  const payload = await response.json();
  expect(payload.broker).toBeFalsy();
  expect(payload.realCapital).toBeFalsy();
  const run = payload.runs.live_discover as LabRun;
  expect(run).toBeTruthy();
  expect(stackedBuys(run)).toEqual([]);
  expect((run.positions || []).length).toBeLessThanOrEqual(1);
  expect((run.pending || []).filter((order) => order.action === 'buy').length).toBeLessThanOrEqual(1);
});

test('journal keeps a sub-cent discovery entry instead of rounding it to zero', async ({ page, request }) => {
  const response = await request.get('/api/labs/live');
  expect(response.ok()).toBeTruthy();
  const payload = await response.json();
  const runs = payload.runs as Record<string, LabRun>;

  for (const run of Object.values(runs)) {
    for (const event of run.events || []) {
      if (event.kind !== 'fill' || !event.price) continue;
      const price = Number(event.price);
      if (price > 0 && price < 1) {
        expect(event.price).not.toBe('0.00');
        expect(event.price).not.toBe('0');
      }
    }
    const entry = run.positions?.[0]?.entry;
    if (entry && Number(entry) > 0 && Number(entry) < 1) {
      expect(entry).not.toBe('0.00');
      expect(entry).not.toBe('0');
    }
  }

  const cheap = Object.entries(runs).find(([, run]) => {
    const entry = Number(run.positions?.[0]?.entry);
    return Number.isFinite(entry) && entry > 0 && entry < 1;
  });

  if (!cheap) {
    await page.goto('/labs/journal?run=live_btc');
    await expect(page.getByText('Fill price')).toBeVisible({ timeout: 25000 });
    await expect(page.locator('dt', { hasText: 'Fill price' }).locator('..')).not.toContainText('$0.00');
    return;
  }

  const [runKey, run] = cheap;
  const entry = String(run.positions?.[0]?.entry);
  await page.goto(`/labs/journal?run=${runKey}`);
  const fillRow = page.locator('dt', { hasText: 'Fill price' }).locator('..');
  await expect(fillRow).toBeVisible({ timeout: 25000 });
  await expect(fillRow).not.toContainText('$0.00');
  await expect(fillRow).toContainText(`$${entry}`);
});

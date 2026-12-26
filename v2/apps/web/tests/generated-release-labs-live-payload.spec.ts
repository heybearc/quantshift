import { test, expect } from '@playwright/test';

test('live Labs API returns simulation books without hitting the stdout buffer', async ({ request }) => {
  const response = await request.get('/api/labs/live');
  expect(response.ok()).toBeTruthy();
  const payload = await response.json();
  expect(payload.broker).toBeFalsy();
  expect(payload.realCapital).toBeFalsy();
  expect(payload.orders).toBeFalsy();
  expect(payload.live_feed).toBeTruthy();
  expect(payload.runs.live).toBeTruthy();
  expect(payload.runs.live_btc).toBeTruthy();
  expect(payload.runs.live_discover).toBeTruthy();
  expect(Array.isArray(payload.symbols)).toBeTruthy();
  expect(payload.symbols.length).toBeGreaterThan(8);
  expect(payload.symbols.length).toBeLessThanOrEqual(100);
  const rejects = (payload.runs.live_discover.events || []).filter(
    (event: { kind?: string }) => event.kind === "order_rejected",
  );
  expect(rejects.length).toBeLessThanOrEqual(20);
});

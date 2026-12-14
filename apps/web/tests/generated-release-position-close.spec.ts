import { test, expect } from '@playwright/test';
import { login } from './test-helpers';

/**
 * Generated for My book Close.
 * Close must sell the shares already shown for that holding, and the desk
 * must say a sell cannot be larger than the position.
 */

test('Close sells the shares already held', async ({ page }) => {
  const connection = {
    id: 'paper-close',
    venue: 'alpaca',
    environment: 'paper',
    label: 'Paper desk',
    status: 'connected',
    keyHint: '••••test',
    snapshot: {
      account: 'paper',
      currency: 'USD',
      cash: '1000',
      equity: '1100',
      buyingPower: '1000',
      holdings: [{ symbol: 'AAPL', quantity: '5', value: '1000' }],
    },
  };

  await page.route('**/api/me/brokers/connections', async (route) => {
    if (route.request().method() !== 'GET') {
      await route.continue();
      return;
    }
    const response = await route.fetch();
    const body = await response.json();
    body.connections = [connection];
    await route.fulfill({ response, json: body });
  });

  await page.route('**/api/me/brokers/connections/paper-close/orders', async (route) => {
    const body = route.request().postDataJSON();
    expect(body).toMatchObject({
      symbol: 'AAPL',
      side: 'sell',
      quantity: '5',
      close: true,
    });
    await route.fulfill({
      json: {
        order: {
          side: 'sell',
          quantity: '5',
          symbol: 'AAPL',
          brokerOrderId: 'close-test',
        },
      },
    });
  });

  await page.route('**/api/me/brokers/connections/paper-close/account', async (route) => {
    await route.fulfill({ json: { connection } });
  });

  await login(page);
  await page.goto('/my-book');
  await page.getByRole('button', { name: 'My brokers' }).click();

  await expect(page.getByText('AAPL 5')).toBeVisible();
  await expect(
    page.getByText('Close sells the whole position at the market while that session is open. A sell cannot be larger than the position.')
  ).toBeVisible();

  await page.getByRole('button', { name: 'Close' }).click();
  await expect(page.getByText('sell 5 AAPL accepted (close-test).')).toBeVisible();
});

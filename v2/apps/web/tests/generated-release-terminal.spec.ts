import { expect, test } from "@playwright/test";

test("Overview opens Terminal and keeps Labs research", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Overview", level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: "Terminal", exact: true })).toHaveAttribute("href", "/labs");
  await expect(page.getByRole("link", { name: "Open Terminal" })).toHaveAttribute("href", "/labs");
  await expect(page.getByRole("link", { name: "Open Labs research" })).toHaveAttribute("href", "/labs/research");
  await page.getByRole("link", { name: "Open Terminal" }).click();
  await expect(page).toHaveURL(/\/labs$/);
  await expect(page.getByRole("heading", { name: "Terminal", level: 1 })).toBeVisible();
});

test("default Terminal loads the live Coinbase paper feed", async ({ page, request }) => {
  const live = await request.get("/api/labs/live");
  expect(live.ok()).toBeTruthy();
  const payload = await live.json();
  expect(payload.broker).toBeFalsy();
  expect(payload.realCapital).toBeFalsy();
  expect(payload.orders).toBeFalsy();
  const rejects = (payload.runs?.live_discover?.events || []).filter(
    (event: { kind?: string }) => event.kind === "order_rejected",
  );
  expect(rejects.length).toBeLessThanOrEqual(20);

  await page.goto("/labs");
  await expect(page.getByRole("heading", { name: "Terminal", level: 1 })).toBeVisible();
  await expect(page.getByTestId("run-source")).toContainText("Live Coinbase public feed");
  await expect(page.getByTestId("run-source")).toContainText("No broker");
  await expect(page.getByLabel("Run")).toHaveValue("live");
  await expect(page.locator("[data-role]")).toHaveCount(6);
  await expect(page.locator("[data-stage]")).toHaveCount(5);
});

test("pinned recorded tape survives Observation with reduced motion", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/labs?run=paper&cursor=5");
  await expect(page.getByTestId("replay-event")).toContainText("event 5/");
  await expect(page.getByRole("button", { name: "Enable motion" })).toBeVisible();
  await page.getByRole("link", { name: "Open Observation" }).click();
  await expect(page.getByRole("link", { name: "Exit to Terminal" })).toBeVisible();
  await page.getByRole("link", { name: "Exit to Terminal" }).click();
  await expect(page).toHaveURL(/\/labs\?run=paper&cursor=5$/);
  await expect(page.locator(".qs-signal")).toHaveCount(0);
});

test("Terminal stays usable at a 390px viewport", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/labs?run=paper&cursor=5");
  await expect(page.getByTestId("ledger-position")).toBeVisible();
  await expect(page.locator("[data-role]")).toHaveCount(6);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

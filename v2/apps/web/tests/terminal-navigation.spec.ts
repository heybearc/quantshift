import { expect, test } from "@playwright/test";

test("Overview offers direct Terminal links and retains Research", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("link", { name: "Terminal", exact: true })).toHaveAttribute("href", "/labs");
  await expect(page.getByRole("link", { name: "Open Labs research" })).toHaveAttribute("href", "/labs/research");
  await page.getByRole("link", { name: "Open Terminal" }).click();
  await expect(page).toHaveURL(/\/labs$/);
});

test("pinned tape survives the Observation round trip with reduced motion", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/labs?run=paper&cursor=5");
  await expect(page.getByTestId("replay-event")).toContainText("event 5/");
  await expect(page.getByRole("button", { name: "Enable motion" })).toBeVisible();
  await page.getByRole("link", { name: "Open Observation" }).click();
  await page.getByRole("link", { name: "Exit to Terminal" }).click();
  await expect(page).toHaveURL(/\/labs\?run=paper&cursor=5$/);
  await expect(page.locator(".qs-signal")).toHaveCount(0);
});

for (const width of [1440,1280,768,390,375,320]) {
  test(`Terminal fits ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/labs?run=paper&cursor=5");
    await expect(page.getByTestId("ledger-position")).toBeVisible();
    await expect(page.locator("[data-role]")).toHaveCount(6);
    await expect(page.locator("[data-stage]")).toHaveCount(5);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
  });
}

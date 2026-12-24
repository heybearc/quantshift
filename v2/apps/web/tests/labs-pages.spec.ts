import { test, expect } from '@playwright/test';

const PAGES: Array<[string, string]> = [
  ['/labs/research', 'Research notebook'],
  ['/labs/experiments', 'Experiments'],
  ['/labs/moonshot', 'Moonshot'],
  ['/labs/arena', 'Arena'],
  ['/labs/leaderboard', 'Leaderboard'],
  ['/labs/candidates/184', 'Candidate 184'],
  ['/labs/validation', 'Validation'],
  ['/governance', 'Governance'],
  ['/strategies/registry', 'Strategy registry'],
  ['/promotions', 'Promotions'],
  ['/command', 'Command'],
  ['/command/portfolio', 'Command portfolio'],
  ['/command/agents', 'Command agents'],
  ['/command/strategies', 'Command strategies'],
  ['/command/decisions', 'Command decisions'],
  ['/command/mandates', 'Mandates'],
  ['/command/approvals', 'Command approvals'],
  ['/command/interventions', 'Interventions'],
  ['/command/briefings', 'Briefings'],
  ['/ops', 'Operations'],
  ['/ops/security', 'Security boundaries'],
  ['/ops/restore', 'Restore drills'],
  ['/ops/reliability', 'Reliability'],
  ['/ops/rollout', 'Rollout targets'],
  ['/ops/retirement', 'Retirement rehearsal'],
];

for (const [path, heading] of PAGES) {
  test(`${path} renders ${heading}`, async ({ page }) => {
    await page.goto(path);
    await expect(page.getByRole('heading', { name: heading, level: 1 })).toBeVisible();
    await expect(page.getByText('QuantShift v2')).toBeVisible();
  });
}

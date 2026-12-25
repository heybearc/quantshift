# QuantShift v2 run log

## 2026-12-23

- Confirmed original checkout still dirty on `main` at `a4a0694`.
- Wrote private recovery copies and verified bundle restore.
- Created worktree `/Users/cory/Projects/quantshift-v2` on `feature/v2-offline`.
- Left original dirty notes and submodule untouched.
- No commit, push, deploy, broker, or paid API call in this implementation turn.
- Offline pytest: 26 passed.
- Labs UI built with Next.js 14.2.35 and verified locally on port 3012.
- Playwright covered the Coinbase loss, Kraken counterfactual, delayed $102 fill, rejected short, reset, replay, candidate 184, Command denial, and a 390px viewport.
- QS-04 research loop: charter, clocked tools, isolated memories, frozen Architect v15 versus adaptive Autonomous v16, versioned budget, invalid replies, and denied secret requests.
- Offline pytest: 38 passed.
- Playwright covered `/labs/research`, Architect, Autonomous, compare, costs, nav, Labs reset, and a 390px research viewport.
- QS-05 experiments: six equal-start books, Moonshot sessions for win/loss/no-trade/zero/timeout, scripted Arena adapters, read-only ingestion, and a frozen 30-day prospective pilot.
- Offline pytest: 46 passed.
- Labs pages at `/labs/experiments`, `/labs/compare`, `/labs/moonshot`, `/labs/arena`, and `/labs/leaderboard` read the exported fixture.
- Chrome and Playwright covered those pages, Reset to $10000.00, Replay to $9998.97, and a 390px Moonshot viewport.
- QS-06 governance: immutable registry, candidate 184 report, version diff, independent validation, scoped approval, champion/challenger, suspend, and rollback.
- Offline pytest: 58 passed.
- Governance pages at `/governance`, `/labs/candidates/184`, `/labs/validation`, `/strategies/registry`, and `/promotions` read the exported fixture.
- Playwright covered those pages, Command denial, Reset to $10000.00, Replay to $9998.97, and a 390px Governance viewport.

## 2026-12-24

- QS-07 Command: simulation mandate, portfolio arbitration, agent roster, interventions, briefing, and research request 472.
- Offline pytest: 74 passed.
- Command pages at `/command`, `/command/portfolio`, `/command/agents`, `/command/strategies`, `/command/decisions`, `/command/mandates`, `/command/approvals`, `/command/interventions`, and `/command/briefings` read the exported fixture.
- Local Playwright covered the Labs gate, Command pages, Reset, and request 472. Candidate 184 stays blocked. Live capital stays 0.00.
- Chrome on port 3013 showed Command overview, portfolio, mandates, interventions, briefings, Labs Reset to $10000.00, and Governance still blocking candidate 184.
- Deployed `c7010db` to STANDBY GREEN CT210. Labs Playwright 29/29 against https://green.quantshift.io. LIVE stayed BLUE CT209.
- QS-08 operations: security identities, restore drill, reliability, CT209/CT210 rollout targets, retirement rehearsal, and T26 live-path denial.
- Offline pytest: 82 passed.
- Operations pages at `/ops`, `/ops/security`, `/ops/restore`, `/ops/reliability`, `/ops/rollout`, and `/ops/retirement` read the exported fixture.
- Local Playwright 38/38 on port 3013. Chrome showed Operations simulation-only, live path false, restore cash 9497.00, CT209/CT210 targets, Labs Reset to $10000.00, and Command still simulation-only.
- Deployed `f945850` to STANDBY GREEN CT210. Labs Playwright 38/38 against https://green.quantshift.io. Chrome showed STANDBY Operations. LIVE stayed BLUE CT209.

## 2026-12-25

- Discovery paper book: deterministic mid-move screen on live and recorded Coinbase public quotes. Fail closed on stale quotes. 90-day raw quote retention. Forward window 90 days and 100 closes. Ranking cannot promote.
- Offline pytest: 104 passed.
- Deployed `72868e5` to STANDBY BLUE CT209. qa-01 Labs 60/60 against https://blue.quantshift.io. LIVE stayed GREEN CT210 v2.5.0.
- `/ship` and `/sync` released v2.6.0. qa-01 Labs gate 63/63 plus 5 generated tests against https://blue.quantshift.io. LIVE BLUE CT209 `e866e74`. STANDBY GREEN CT210 `e866e74`. Apex `/api/version` is 2.6.0 simulation.
- Scaled live Coinbase feed: public USD universe ranked by 24h quote volume, cap 100, stablecoin bases excluded. Recorded tape stays on 8 pairs. Pytest 111. Deployed `d040a66` to STANDBY GREEN CT210. qa-01 Labs 65/65 against https://green.quantshift.io. LIVE stayed BLUE CT209 v2.6.0.
- Live payload and discovery accounting: 8 MB stdout buffer, trim stale discovery decisions, fill pending buys before the next screen, keep sub-cent entries, restart a zero-entry discovery book. Pytest 116. Deployed `d6a3b06` to STANDBY GREEN CT210. qa-01 Labs 66/66 against https://green.quantshift.io. LIVE stayed BLUE CT209 v2.6.0. LIVE `/api/labs/live` remains 503 until `/ship`.
- `/ship` and `/sync` released v2.7.0. qa-01 Labs gate 68/68 plus 8 generated tests against https://green.quantshift.io. LIVE GREEN CT210 `2ca7e24`. STANDBY BLUE CT209 `2ca7e24`. Apex `/api/version` is 2.7.0 simulation. Apex `/api/labs/live` is 200 with 100 pairs.

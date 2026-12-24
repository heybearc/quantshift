# Rebuild delivery plan | Repository evidence and checkpoints

## A. Start with an archive decision

Cory's final clarification supersedes the incremental migration approach. Build a clean v2 and evaluate legacy code on its merits. Full v1 archival is acceptable. The old app has no production-product continuity requirement. Do not require the old validation clock to expire, old URLs to survive or active v1 deployment colors to dictate the new design.

Before changing the project, verify actual checkout, remotes without displaying credentials, branches, nested repositories, running services and environment boundaries. At handoff the local root is /Users/cory/Projects/quantshift on main at a4a0694dc95c130d312fdc4e10a4853ce3bb0435. Upstream state and running hosts were not independently verified. There were existing modifications to NOTES-TODAY.md, PLAN.md, TASK-STATE.md and the .cloudy-work submodule. Respect them. The local user may have changed more since.

1. Inventory tracked, untracked, ignored and nested work by name and ownership. Do not print secrets. A branch or tag alone omits uncommitted and submodule changes. Keep v1 in place initially, record exact revisions, preserve outstanding work privately and verify a recoverable source snapshot and restore path before cleanup. Treat data, credentials, deployment configuration, schedules, local changes and source as different backup classes.
2. For implementation, prefer a new worktree/branch from the verified baseline and a fresh scaffold. Keep governance and required project tooling. Build an explicit keep/refactor/replace/archive inventory with evidence, owner and tests. Ensure the old and new processes cannot consume the same queues, broker credentials or ledgers.
3. If the old paper window is abandoned, mark it retired or incomplete with a timestamp and reason. Preserve its history without reporting it as successful. Do not put Labs closes into the old house sample. Keep historical data read-only and outside v2 training and validation unless deliberately versioned. Do not import historical P&L as v2 balances.
4. When an actual retirement is authorized, inventory schedulers, outstanding simulated positions, leased writers and service dependencies. Quiesce intake, preserve state, verify backups, disable legacy schedules deliberately and retain the archival manifest. Stop short of irreversible deletion. Never drop shared infrastructure, reset dirty work, overwrite .cloudy-work or disable operator protections as a cleanup shortcut.
5. Keep new release governance explicit. The repo has a standby automation rule for completed implementation tasks and may have stop hooks. Check branch and team mode, scope and opt-outs at the start of each session. The handoff and planning pass is docs only. It does not authorize deploy, commit, push, service restart, paid tools or a capital-enabled build. Later releases must identify the correct new target. No v1 host is implicitly a v2 test host.

## B. Repository map and audit

Review the code at the current revision before copying it. Paths below are relative to heybearc/quantshift. The older notes recorded v1.24.1 at 9fa1103 on green, blue and CT100. CT101 was stopped, Kraken and sprint simulated. Kraken live execution lacked a strategy cycle. Keep any surviving legacy capital paths disabled. Recent service heartbeats were distinct from actual trading outcomes. Use TASK-STATE.md, NOTES-TODAY.md, PLAN.md and DECISIONS.md alongside active code. Prefer newer decisions over stale roadmap items such as automatic Redis failover. Relevant decisions include D-QS-026, 031, 032, 033, 035, 036 and 037.

| Legacy evidence | V2 decision |
|---|---|
| packages/core/src/quantshift_core/shadow_book.py | Preserve the Classic policy as a controlled comparison. Replace its implicit simulator, context selection, cost handling and journal for research. |
| packages/core/src/quantshift_core/ai_house_book.py | Inspect isolated names, marking and side logic. Replace ledger-diff inference, same-side quantity blindness and separate non-atomic sync with event postings. |
| apps/bots/run_bot_v3.py and config/{equity,crypto,kraken,kraken_sprint}_config.yaml | Capture limits, venue mechanics and known behavior as fixtures. Replace coupled process startup. Do not import the broker executor into Labs. |
| strategy_catalog.py, strategy_contest.py and strategy_orchestrator.py in the core package | Salvage strategy definitions and observations selectively. Existing catalog separates seven journal-only candidates and two executable equity setups. Replace automatic eligibility inference with a governed registry. |
| strategy_learner.py, parameter_optimizer.py, backtesting.py, optimization_scheduler.py, strategy_automation_manager.py | Review temporal splits, neighborhood search and backtest utilities with fresh tests. Exclude leakage, old account mutations and automatic activation paths. |
| candles.py, position_sizing.py, indicators, risk checks, data adapters | Reuse pure functions on passing fixtures. Isolate side effects, timezones and market-specific assumptions. |
| honest_evaluation.py, apps/web/lib/{honest-evaluation,fill-cost,paper-window}.ts and apps/web/app/api/bot/evaluation/route.ts | Converge on one versioned scoring definition driven from net postings. Keep cross-language golden tests. Separate fixed windows and venue-specific scorecards. |
| apps/web/components/{navigation,layout-wrapper,protected-route}.tsx, apps/web/app/(protected), apps/web/prisma | Review auth and app shell. Prefer clean layouts and schema with server-side authorization. Keep useful operational and administrative functions only. |
| scripts/release-test.sh, scripts/bot-release-check.sh, apps/web/tests and infrastructure | Reuse release and monitoring concepts after inspecting target names. A web color change does not roll back the bot. No old script runs against current machines during discovery. |

### Findings to reproduce

- The current model receives a short list ranked by absolute last-bar move, up to 12 equities or 20 crypto names plus available holdings. It sees last price, bar change, 20-bar high/low and available daily 5/20/60-day changes and range position. It receives cash, equity and holdings. Its fresh tool-free prompt requests buy/sell/hold, weight and a brief reason. There is no longitudinal hypothesis memory in that call. The source defaults to composer-2.5 with a documented grok-4.7 fallback plan. Verify availability rather than hardcoding either. Do not use another project's credential or subscription by default.
- Equity usually decides after the daily close, maximum two new names. Crypto uses completed 15-minute bars, two new names per bar and four bars minimum hold. A trend reversal exception in prose is absent from the time check. Confirm the code handles position limits for shorts, invalid weights, unknown names and conflicting actions. Keep Coinbase long only for the matched baseline. Never relax limits to force activity.
- Current Python fills can use the same price that triggered the decision. A held position without a quote may revert to entry. Holds disappear from the accepted and rejected arrays. Accepted intent can disappear without a fill. Database load failure can silently open a flat book. Preserve explicit outcomes, fail safely and capture recovery state.
- The TypeScript scorer deducts fees at evaluation. The AI balance remains gross. Reproduced five units at $100 sold at $101, with a hold in between. Gross $5 on a $10,000 initial account becomes −$1.03 on Coinbase or +$0.98 on Kraken under the test fees. An uncharged balance changes subsequent sizing. The detailed regression fixtures are bundled.
- The current AI comparison aggregates selected venues after ten AI closes and compares dollars per close. It can label a less-negative score a win. Score queries have a lower bound without an enforced end. Closed-trade drawdown starting at a generic $10,000 misses open losses and book-specific capital. The shadow comparison can mix marked equity and gross closed results. AI Sprint is named separately from the standard AI comparison. Retire these promotion assumptions.
- The legacy paper gate ran Dec 18, 2026 to Jan 15, 2027, four weeks, at least ten qualifying closes across equity, Coinbase and Kraken, positive estimated net expectancy, profit factor ≥ 1.3 and drawdown < 15%. Eligible strategies were TradeConfidentSetup (washout), VolatilityBreakoutSetup and BandSnapSetup on their specified books. AI, sprint and previous windows excluded. This is historical evidence only.
- Earlier tests passed 17 cases in the shadow and AI house suites. Handoff check passed 38 cases across test_shadow_book, test_ai_house_book, test_honest_evaluation, test_strategy_contest, test_strategy_learner and test_paper_resets with 12 warnings including deprecated UTC calls. No full platform or deployment validation implied.

## C. Execution sequence

Each item is a deliverable, not a feature toggle that can turn off validation. Keep status, evidence, dependency, likely paths and owner decision in a durable checkpoint. First achieve one genuine end-to-end path before expanding the portfolio count.

| ID | Milestone | Observable acceptance | Tests |
|---|---|---|---|
| QS-00 | Inventory, archive and design | Recovery map, v1 disposition, v2 boundary, assumptions, risks and feature traceability. No running-system changes. | T01 |
| QS-01 | Independent simulator | Reproducible synthetic book with costs, causal quotes, holds and one net balance. No network, paid provider, broker import or external database. | T02–T08 |
| QS-02 | Evidence and evaluator | Event journal, time travel prevention, replay, marked curves, independent scores, matched comparison and cost attribution. | T06–T12 |
| QS-03 | Vertical UI slice | Golden Labs terminal shows the fixture and rejected order, links evidence to equity and replays from events. No hardcoded metrics outside demo data. | T13–T14 |
| QS-04 | Research loop | Charter, tools, policy genealogy, AI-authored frozen vs adaptive portfolio, versioned budget, invalid replies and research memory. | T09–T12, T15 |
| QS-05 | Experiments | All six equal-start comparisons, separate Moonshot, Arena, read-only market ingestion when scoped, provider adapter tests and fresh prospective pilot. | T10–T16 |
| QS-06 | Governance | Component registry, candidate report, version diff, independent validation and review, scoped approval, champion/challenger, rollback. | T17–T19 |
| QS-07 | Command | Portfolio arbitration, mandate controls, agent roster, executive briefing and research feedback loop. Simulated shadow then paper. | T18–T23 |
| QS-08 | Operational readiness | Security boundaries, restore drills, reliability, rollout and retirement evidence. New targets confirmed before any authorized deployment. | T01, T19–T25 |
| QS-09 | Optional future live pilot | Separate decision record, terms and controls review, authorized limited rollout, independent halt and continuing oversight. Outside current execution scope. | T26 |

### First useful demo

Cory opens the terminal and picks the five-unit test. He sees the $5 gross gain change into a $1.03 loss, opens the preserved hold, sees the fee components, replays a delayed quote and compares the $0.98 Kraken counterfactual without mixing ledgers. One simulated adjustment moves from a research hypothesis into a frozen candidate, an evaluator rejects insufficient evidence, and Command cannot allocate to it.

### Planning assumptions

The initial sketch estimated 10–15 hours dashboard and infrastructure, 15–25 scanner, 15–25 token risk, 25–40 strategy, 20–30 simulator, 20–35 wallet and execution, 20–30 analytics, 30–50 security and testing, 155–250 hours in total for the earlier smaller concept. Those figures do not estimate this rebuild. Re-estimate per milestone with explicit dependencies, inference and data budgets, storage and headroom. Continuing simulation for 6–12 months is acceptable. No calendar date grants capital access.

Use ChatGPT/Codex for independent design critique, research methodology and code audits if useful. Cursor owns the implementation working context, tests, delivery plan, checkpoints and project workflow. The user's goal is the product and its evidence, regardless of which model authors a component.

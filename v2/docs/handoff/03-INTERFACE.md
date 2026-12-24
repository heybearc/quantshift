# Product design | QuantShift Labs, Governance and Command

## Visual sources and interpretation

Use [the actual interactive prototype](references/QuantShift-Labs.html) and [the original dashboard image](references/X-dashboard-reference.webp) together. The linked [Virginia post on X](https://x.com/virginia01x/status/2135423529751286115?s=10) inspired the activity visualization. The 960 × 1200 image is an attributed private reference. Do not ship its logo, branding or claimed performance. The prototype is a self-contained HTML demo with sample data. It includes its Lucide license. Its logic was checked offline. Browser rendering still needs visual QA.

Reference context — the author claimed $120 to $64,827.52 in eight hours, $64,707.52 net, roughly 540×, 467 opportunities, 691 decisions, 112 trades with 87 wins and 25 losses, five winners worth $10,780 and three late gains totaling $6,417.28. A 17-second clip showed 09:14–17:14 MSK. The image says **Illustrative trade data**. No verified performance is established. Reproduce the clarity and ability to replay activity, never preset a win. Even the earlier 0.05%, 0.10%, 0.25%, 0.50% and 1% daily compounding examples were arithmetic illustrations. They are not targets or projections.

## Identity and navigation

- Preserve the QuantShift atom identity where useful. Give Labs a near-black trading terminal with a metallic gold atom, subtle motion and a warm highlighted decision path. Command can retain professional dark navy and cyan/blue. Governance should emphasize evidence, changes and authority. Do not transplant the crowded v1 sidebar into the terminal.
- Reference tokens from the mockup — background #08090B, panel #111215, border #292A2F, secondary #999BA4, text #F3F3F4, gold #FFCE62, gain #5EDAB1, loss #FF847D, comparison #A491EF. Use clean system sans for hierarchy and tabular monospace for timestamps, counts, price and P&L. Keep dense legible panels with restrained borders, sparing glow and visible keyboard focus.
- Use division-level navigation and protected deep links. Labs gets a full-width workspace with Terminal, Compare, Research, Journal and Moonshot primary tabs. Surface Arena, Experiments, Agents, Costs and Governance without burying actions. Keep descriptive breadcrumbs, direct access to the decision log, persistent mode and health, UTC by default with labeled exchange or local times.
- Top bar includes logo, mode, run selector, wallet balance, session clock and order/win/loss summary. Show separate labels for demo, replay, historical test, forward simulation, shadow, paper and future capital mode. A green deployment indicator must never look like trading permission. No live switch on a research page.
- Match the reference's scannable hierarchy. Left column has six individually clickable roles, job status, current subject, last input, errors and latest concise rationale. Center upper band shows Scan → Research → Decide → Validate → Record with a glowing atom, market cards, order intent, risk outcome, allocations, blocked count, last P&L and journal totals. Expose the intermediate sizing and simulated fills in details. Animation follows event timestamps. Pause on stale input. No fake live movement.
- Center lower chart defaults to net equity, benchmark and drawdown. Provide 24H, 7D, 30D and session views, hover, touch and keyboard equivalents, gross/net split, currency and percentage, cash, chart scrub, data quality and a trade-specific candlestick/volume panel with actual simulated marks. Show entry, stop, exit, cost and thesis on selection.
- Right rail streams chronological decisions, holds and rejected ideas with filterable tags, timestamps, reasons, related evidence and next-review conditions. Bottom tables show portfolio ranks and a trade log with symbol, strategy, allocation, entry/exit, fees, realized result and status. Link all counts and metrics to underlying events.
- Replay an entire eight-hour session in approximately 17 seconds or at selectable speed, pause, scrub, seek a decision, resume, reset and watch all panels rewind together. Replay uses immutable events with no new decisions. Observation mode hides editing and navigation chrome for a dedicated monitor. Preserve mode, health, last event, data age, critical warnings and authorized stop access. Support reduced motion and no color-only status. Verify at wide desktop, 1280, tablet and narrow mobile. On mobile prioritize value, current decision and incidents. Tables may scroll horizontally.
- Handle empty, queued, loading, no opportunity, deliberate cash, model timeout, error, denied permission, budget exhausted, closed exchange, incomplete data, stale, offline, paused, suspended and archived states. Communicate last-known figures without implying freshness. Ensure browser refresh and reconnect never resubmit an intent.

## Route contract

Use quantshift.io as the primary host with existing sign-in concepts, an optional labs.quantshift.io redirect and deep links. Paths are proposed, not deployed. The indicated numeric IDs are examples. Detail screens may open as route-aware drawers. Use one canonical record behind multiple navigation entry points.

| Route | Must show or do |
|---|---|
| /labs | Autonomous AI terminal, full-screen observation, portfolio selector, timeline and decision flow |
| /labs/compare | Equal-start portfolio curves, net and gross, risk, expectancy, exposure, costs, uncertainty and cash/BTC baselines |
| /labs/agents | Six roles, advanced scanner and sentiment tools, permissions, model/worker health, latency, outcomes and budget |
| /labs/research | Hypotheses, AI memory, research requests, test plans, negative results, evidence and version history |
| /labs/experiments | Scheduled, running, historical and failed trials, point-in-time run IDs and input provenance |
| /labs/portfolios/autonomous | Adaptive mandate, policy revisions, open risk and lessons |
| /labs/portfolios/architect | Frozen initial policy, input parity and prospective benchmark |
| /labs/moonshot | $120 eight-hour challenges, replays, complete series and session distribution |
| /labs/journal | All decisions including no-trade and failed actions, searchable by time, book, asset, policy, run and result |
| /labs/replay | Saved session and linked event playback, including chart, feed, risk and ledger |
| /labs/arena | Provider competition with the same information, costs, budget and starting line |
| /labs/leaderboard | Rankings grouped by protocol and time window, uncertainty, trade counts and risk-adjusted views |
| /labs/costs | Tokens, calls, data, compute, budget, latency, failure rates and net benefit after spend |
| /labs/settings | Permitted research controls, schedules, universe, sandbox and resource ceilings |
| /labs/candidates | Discoveries ready for review, filters and screening failures |
| /labs/candidates/184 | Candidate evidence, provenance, code or configuration diff, limitations and review actions |
| /labs/validation | Independent test results and holdout status with protected evaluator permissions |
| /promotions | Governance queue for validation, shadow, paper, suspension and version changes |
| /promotions/184 | Approval detail, owner decision, review notes, scope, expiry and rollback plan |
| /strategies/registry | Versioned component registry, current champion, shadow challenger and lineage |
| /strategies/registry/184/versions | Version history with active scopes and related approvals |
| /strategies/registry/184/compare | Side-by-side policy changes, trade attribution, matched performance and risk |
| /strategies/registry/184/rollback | Recovery preview, open-position ownership, affected orders, audit and scoped confirmation |
| /governance | Policies, validation criteria, permissions, approval requirements and audit |
| /command | Executive overview, mandate health, decisions, allocation, incidents, controls and daily summary |
| /command/portfolio | Cash, exposures, net equity, consolidated positions, reservations and allocation history |
| /command/agents | CIO, manager, analyst and deterministic control status, model versions and permissions |
| /command/strategies | Active, watching, standby, suspended, unallocated and retired versions with rationale |
| /command/decisions | Evidence, intents, approvals, rejections, execution and costs with drill-through |
| /command/mandates | Grant, edit as a new version, expire or revoke authority and view scope changes |
| /command/approvals | Owner view of the same governance queue, scoped to Command |
| /command/interventions | Pause entries, reconcile, inspect outstanding orders, revoke, log manual actions and recover |
| /command/briefings | Daily reports and production requests to Labs with linked evidence |

Existing /dashboard, /my-book, /symbols, /strategies, /monitoring, /trades, /positions, /performance, /evaluation, /regime, /risk, /optimization, /settings/notifications, /help and administration are an inventory. Map useful workflows to the new design. Redirect, retire or replace deliberately. Old URLs are optional. Retain appropriate sign-in, operator permissions, audit, invitations, notifications, service health and release diagnostics where needed.

### Implementation boundaries

Suggested Next.js groups under apps/web/app/(protected) include labs, promotions, governance, strategies/registry and command. Use dedicated layouts. Proposed server routes under /api/labs, /api/governance, /api/promotions, /api/strategies and /api/command enforce scope independently. Read snapshots followed by a resumable ordered event stream with sequence IDs, deduplication and gap recovery. POST actions accept idempotency keys, reason and expected object version. Never mutate state on a GET or by rendering a deep link. Approvals show the exact artifact and effect before confirmation.

### Example content that should be possible to display

- The original demo shows $10,347.80 adaptive against $10,186.20 Architect on $10,000, v15, a held SOL, hypothesis R-17, retired R-16 and a simulated losing Moonshot ending at $114.72. These are synthetic fixtures only. The old HTML is a design artifact, not a production data or replay engine.
- Example overnight report — 34 hypotheses evaluated, 29 rejected, three in historical testing, two in forward simulation. The model attributed losses to friction, reduced trading frequency by 62%, retired v14, began v15 and held 78% cash. Link each claim to evidence.
- Example candidate 184 — Adaptive Liquidity Breakout v3.7, 94 observed days, 386 trades, 61.4% win rate, +18.72% net return, 1.84 profit factor, 6.21% maximum drawdown, 1.92 Sharpe, +7.14% benchmark, fee stress passed, independent validation pending. Explain weak sideways-market behavior. Pending must block advancement.
- The owner must be able to ask why an asset was skipped, why a challenger lost, why cash increased and what will happen on rollback without searching server logs.

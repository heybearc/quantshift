# QuantShift v2 | Product and architecture specification

**Design decision** Build the intended end state from the start. QuantShift is pre-production. Use a clean architecture with selective reuse. The current app is a source of code, operating lessons and historical evidence. It is disposable once archived safely. “Production” below describes the eventual operating division. A deployed web page confers no trading rights.

## 1. Product contract

A human-governed autonomous investment research and portfolio platform with three divisions. Cory is the investment committee. He grants, limits and revokes authority, sees all decisions and handles exceptions. AI handles daily research and management inside that authority. Eligibility is distinct from activation. Approved strategies may be inactive, receive zero weight or be suspended. There is no trade quota.

| Division | Owns | Authority and separation |
|---|---|---|
| QuantShift Labs | Discovery, experimentation, Arena, strategy variants, failure analysis, Moonshot | Free to propose and revise simulated policies, lose all virtual capital and learn. No broker or deployment capability. |
| QuantShift Governance | Registry, independent replay, validation, approvals, mandates, limits, audit, version retirement | Enforces eligibility, scope and human decisions. A research actor cannot validate or approve its own work. |
| QuantShift Command | Operating portfolio, strategy selection, risk oversight, interventions, briefings, production feedback | Starts with shadow and paper only. A future real-money environment remains disabled and separately controlled. |

Use one versioned orchestration contract with different runtime permissions. Only approved artifacts cross boundaries. No running Labs process changes into a broker process. Every running portfolio is explicitly labeled by operating mode and environment. Keep deployment color, application availability, market-data freshness and capital mode separate everywhere.

```mermaid
flowchart TD
  D[Point-in-time observations] --> L[Labs research and simulated portfolios]
  L --> C[Frozen candidate and evidence]
  C --> V[Independent validation]
  V --> G[Human governance and registry]
  G --> S[Command shadow then paper]
  S --> P[Portfolio proposals]
  P --> R[Independent risk and cash checks]
  R --> E[Simulated execution and ledger]
  E --> M[Performance analysis]
  M --> Q[Research requests]
  Q --> L
  H[Owner controls] --> G
  H --> R
  V -->|Rejected or inconclusive| L
```

## 2. The shared engine

Prefer a modular Python core and typed web boundary. Keep the first offline slice small enough to run locally without infrastructure. A logical role can be a pure function, scheduled job or model call. Avoid a model call for arithmetic. Multiple agents share a consistent portfolio view with one authoritative allocator and ledger writer per book. No agent independently spends a shared balance.

| Component | Responsibilities |
|---|---|
| Market data | Time-stamped point-in-time symbol universes, venue rules, candles, trades, quotes, depth where captured, data quality, market hours, regime, explicit as-of availability. Preserve delistings and bad or missing data. |
| Research workspace | Journal, versioned hypotheses, short summaries, context retrieval, experiment scheduling, bounded read-only queries, replay, registered alternatives and failures. |
| Strategy engine | Reproducible features, strategy definitions, parameters, open and exit intent, expected horizon, confidence and invalidation. Support deterministic, statistical, ML and AI-directed policies. |
| Portfolio manager | Consolidate intents to targets, resolve conflicts, de-duplicate common exposures, reserve cash, set allocations and track how each strategy contributes. |
| Risk and mandate service | Deterministic and independently testable. Validate version, venue, model, operating mode, limits, cash, data freshness, concentration, correlations, leverage, drawdown, liquidity and outstanding commitments. Final veto. |
| Execution | Intent → validated order → simulated venue acknowledgement → partial or complete fills, rejection, cancel or expiry. Stable identifiers and reconciliation on restart. The default build has no real order path. |
| Accounting | Append-only events, balanced postings, fee reservations, actual cash and positions, marked exposure and liquidation equity, explicit stale prices, period snapshots, model cost and data cost attribution. |
| Evaluation | Separate read-only scorer, fixed comparison windows, blind holdout, regime breakdown, replay of saved decisions, failure reasons, distributions, adverse scenarios and portfolio-level risk. |
| Governance | Immutable releases, evidence bundles, review and scoped human approval, authority expiry, override, independent suspension, retirement, rollback, release health. |
| Operations | Health, telemetry, daily briefings, approval queue, incidents, operator controls and feedback to Labs. |

### Authority design

Create separate runtime identities for data ingestion, research, simulation, evaluation, registry, approval, operator read, Command orchestration and any future execution service. Separate permissions at service and storage level. UI visibility is insufficient. Each request carries run, book, environment and actor scope. Reauthorize mutations on the server, with idempotency, audit, expiry and version preconditions. A copied file, prompt, API parameter, feature flag or model response must never grant capabilities.

- Research tools expose historical slices only through the run clock. Validate outputs against a typed schema and enforce time, calls, tokens, storage, trial and monetary ceilings outside the model. Untrusted market text is data. Restrict egress and keep credentials out of prompts, logs and artifacts. No shell, unrestricted web, production writes, executable self-deployment or score editing.
- Start with a declarative strategy vocabulary and scripted model responses. If later hypotheses need new code, produce a reviewable change with tests in an isolated development process. AI-generated executable logic goes through normal code review and independent validation. No runtime execution of arbitrary generated code.
- Store concise evidence-based rationales, assumptions, expected outcome, policy decisions, rejected alternatives and next-review conditions. No hidden chain-of-thought requirement. Remove secrets and unnecessary personal data before persistence. A research memory may change the next hypothesis. It cannot revise prior evidence.
- Fail closed for unknown policy versions, missing mandates, market data gaps, invalid model output, exhausted budget or ambiguous order state. Pause new exposure, reconcile and maintain authorized protective management for open positions. An outage is distinct from an intentional hold. No silent fallback from one provider or strategy to another.
- A separate hard stop can block new exposure independently of the AI or the web process. Distinguish pause entries, cancel outstanding orders, manage exits, explicit liquidation and revocation. Log who, what, why, when, affected books and resulting state. Require reconciliation before restart. Never assume cancel means flat.

## 3. Autonomous research

### AI charter

> Manage a simulated $10,000 account. Decide what to study, what to trade, when to act, how to size positions, how to manage risk and when to stay in cash. Pursue sustainable risk-adjusted results after costs. Design experiments, challenge your own assumptions, change strategy prospectively and abandon weak ideas. You can choose a concentrated virtual portfolio within the experiment's venue rules. Record enough evidence for an independent reviewer to explain every outcome. You cannot change the clock, ledger, evaluator, original market history, budget or past results. You cannot replenish losses, access real accounts or grant yourself more authority.

**Observe → propose → test → decide → review.** Start without a prescribed investment philosophy. AI chooses its watchlist from the point-in-time eligible universe, features, windows, entry and exit conditions, sizing, cadence and risk policy within the experiment. The platform owns exchange mechanics and experimental integrity. Distinguish an agent-chosen restraint from an externally enforced limit. Use long or cash for the first matched Coinbase spot protocol. Future unrestricted virtual research can use separately documented venue models.

| Role in the reference | Functional implementation |
|---|---|
| Scanner | Monitor new pairs, abnormal volume, liquidity, volatility, price changes and capital flows. Keep opportunity counts distinct from actions. |
| Rug check | In a later DEX track, inspect contract hazards, holder concentration, liquidity availability and lock evidence. Unknown means unverified. Never promise a safe token. |
| Sizer | Convert requested allocation into an affordable amount after order increments, minimums, costs and outstanding reservations. |
| Executor | Apply simulated fills, price impact, latency, failures, exit conditions and trailing exits. |
| Logger | Save proposed and accepted decisions, explicit holds, rejected and skipped opportunities, reasons, allocation and exits. |
| Equity | Independently reconcile cash, fills, open risk, realized and unrealized results, drawdown and net equity. |

The prototype's six visible roles are Market scanner, Researcher, Backtester, Portfolio manager, Risk monitor and Journal. Nest the scanner checks, sizer, execution and accounting functions in the corresponding detail views. Additional research capabilities include whale tracking, sentiment and manipulation assessment, strategy analysis and an independent risk governor. Labels reflect real jobs and state. No decorative fake workers.

### Memory and change control

Before running each trial record owner, parent version, proposed mechanism, prediction, eligible universe, features, assumed costs, horizon, risk limits, benchmark, decision rule, success and failure criteria. Afterward record net outcome, counterfactual, uncertainty, failure class, data issues, cost and proposed next action. Preserve failed trials and rejected hypotheses. Retrieve only information available at that decision time for that agent. Version model, prompt, tools and memory snapshot. Reproducible replay consumes saved responses. A fresh model query constitutes a new run.

Example — evaluate whether volume breakouts still pay when spreads widen. Compare matched liquidity groups, distinguish selection, timing, execution and sizing effects, and reject an idea whose apparent advantage disappears after realistic entry and exit costs. A revised strategy takes effect only for subsequent events and inherits the existing cash, losses and positions. Explicitly define which version manages preexisting exits.

### Experiments

Start with Coinbase spot and the same timestamped eligible symbols, observations, costs, initial capital, start/end and execution rules. Each portfolio has its own ledger. Frozen copies of existing decision rules get the same simulator. Avoid importing open positions or copying historical fills.

| Book | Start | Distinguishing feature |
|---|---:|---|
| Cash | $10,000 | No trades or artificial yield. |
| BTC benchmark | $10,000 | Buy and hold with comparable entry and liquidation assumptions. |
| House | $10,000 | Eligible QuantShift rules frozen at enrollment. |
| AI Classic | $10,000 | Existing AI shortlist, timing, prompt and restrictions preserved as an experimental control. |
| AI Architect | $10,000 | AI authors its policy during development, then it is frozen. It may respond to observations under those rules. |
| AI Autonomous | $10,000 | Starts from the same policy, model, tool permissions, budget and information as Architect. Can research and revise rules prospectively without approval inside simulation. |
| Moonshot | $120 | Independent eight-hour challenge, scheduled fresh session per trial. No intrarun resets. Keep every session. |

Primary question — does adaptive research improve on the same frozen AI policy? Pair daily net returns on matched time intervals. Comparisons against Classic change multiple variables and cannot establish the cause alone. Include exposure, drawdown, days invested, turnover and absolute result versus cash. A smaller loss is still a loss. Explicitly label trade count, opportunity count, hypothesis count, win rate and P&L separately.

- Forward pilot of 30 days for feasibility, then replicate over independent non-overlapping periods. Original exploratory idea of 60–90 days, around 20 competing variants and potentially thousands of virtual trades is a scale target for suitable strategies. Never manufacture trades to hit it. Keep a final untouched prospective period. Freeze objectives, model version, evaluator, data protocol, boundaries and budget before enrollment. Adaptive revisions must respect the assigned arm. Model knowledge may contaminate historical simulations. Repeated inference over a single price path does not create independent market evidence.
- Arena compares OpenAI, Claude, Gemini, Grok, a local open-source model, house and BTC, with cash as an additional baseline. Same $10,000, opportunity feed, venue model, start, budget rules and evaluation clock. Record actual model identifiers, versions, model availability, tool access, latency, failed calls, inference and hosting costs. Compare net return, downside protection, regime adaptation, incremental value of autonomy and results after operating costs. Disclose unequal resources. Run repeated seeds and report variability. Providers are candidates, no paid connection assumed.
- Moonshot deliberately permits aggressive simulated concentration and fast changes within venue rules. Capture $120 starting cash, wall-clock start, end and timezone, fees, minimum size, fill failures, complete equity curve, peak-to-trough loss, median, worst, best, loss distribution, no-trade sessions, bankruptcies and fraction profitable. No cherry-picking. A time-compressed eight-hour replay is a visualization. It cannot accelerate when information became available.
- Extend later to Alpaca equity with exchange sessions, weekends, splits, dividends and point-in-time universes, Kraken and a separately scored sprint cohort. Optional Solana DEX track uses read-only DEX Screener market data, Helius on-chain observations and Jupiter indicative quotes as potential sources. Model liquidity depth, concentrated holders, untradeable exits, network fees, failed or delayed swaps and transaction ordering. No private wallet keys or signing endpoint in Labs. Do not combine DEX, equity and centralized results into a single dollar-per-close contest.

## 4. Simulation integrity and the record of truth

Keep the simulator, accounting and scoring independent of the models. Version fee schedules, market snapshots, calendars, quote precision, participation and latency assumptions. Use fixed decimal values and documented rounding per instrument and fee. Distinguish cash, reserved funds, cost basis, realized gains, unrealized value and estimated liquidation fees.

1. Record exchange time and receipt time in UTC. Enforce both cutoffs. Reject future data even if a historical candle is labeled by its open time. Check each symbol independently. Missing, stale, halted, discontinued and out-of-session assets have distinct states.
2. Save the observation batch and policy fingerprint before deciding. Capture request start, response completion, submission latency and venue eligibility. Buy on the first eligible ask strictly after the cutoff, sell at an eligible bid, with conservative depth, impact, volume participation, latency and partial fills. A decision based on a closed candle cannot execute at that close. With bars only, use the first strictly later eligible open with explicit low-fidelity labeling. Define ambiguous stop/target ordering conservatively.
3. Validate cash including fees, minimums, quantity steps, outstanding orders and portfolio limits. Track intent, risk outcome, submission, venue result and fill separately. Never equate an accepted intent with a trade. Prevent duplicate order IDs across retries. An unknown result requires reconciliation.
4. Atomically record fills, cash, positions and fees. Reserve cash before exposure. Book fees once at entry and exit. Record an estimated close charge only for open liquidation value. Mark using executable prices with stale flags. Do not restore a missing quote to entry price and imply there is no risk. Feed identical net balances to the next model decision and the dashboard.
5. Snapshot asset, strategy and portfolio curves, including open losses and peak-to-trough drawdown. Score a half-open UTC window [start, end). Freeze the end snapshot, positions and exit assumptions. Distinguish flat trades, losses and no trades. Show actual net portfolio return and a second result including attributable data, model and infrastructure costs.
6. Keep ledger postings immutable and corrections as linked events. Recover after duplicate messages, late reports, out-of-order events and worker restarts. A replay must rebuild the same postings and position quantities from stored events without network or paid calls. Do not start a flat new account after a database failure.

### Evaluation details

Use net P&L including fees, spread, modeled impact and opportunity costs where observable. Avoid counting the same friction twice. Report expectancy per closed trade including breakevens, average win and loss, payoff, profit factor, marked maximum drawdown, time underwater, risk-adjusted return, turnover, volatility, concentration, exposure, stale coverage, cost drag, tail loss, net of research spend and relative benchmark performance. Show sample sizes, time basis, annualization and handling of undefined metrics. Undefined profit factor or Sharpe is not an automatic pass.

Report a distribution of paired daily differences with time dependence considered, uncertainty, all tested variants, regime slices, largest-trade contribution and results without top trades. Repeat under double fees, worse spreads, reduced depth, delayed quotes, partial fills, provider timeouts and correlations rising in stress. Pre-register selection rules to limit backtest overfitting and separate development, selection and final holdout. Allow fail, inconclusive and insufficient-data outcomes.

## 5. Governance, registry and promotion

Promote an immutable, testable component. This can be a whole strategy, entry filter, exit or trailing-stop rule, sizing method, regime classifier, approved AI policy with tools and prompt, or a portfolio allocation method. Parameter changes are version changes. One portfolio's success does not authorize a provider, arbitrary code or another venue.

| Stage | Where | What can happen | Advancement evidence |
|---|---|---|---|
| Discovery | Labs | AI researches and revises within simulation | Hypothesis, all trials, inputs, failures and resulting strategy |
| Candidate | Labs to registry | Freeze artifact and submit | Exact source, policy, tests, dependency and data versions plus intended scope |
| Validation | Independent evaluator | Replay and fresh forward comparison | Predefined criteria, evidence integrity, controls, uncertainty and reviewer outcome |
| Shadow | Command | Observe current market events and record hypothetical decisions only | Production data parity, stable signals, runtime health, no orders |
| Paper | Command | End-to-end simulated execution with approved constraints | Reconciliation, intervention drills, costs, portfolio interactions, owner review |
| Limited pilot | Future, separately authorized | Only exact authorized deployment, venue, amount, time and limits | New explicit human decision, readiness checks, close supervision and stop tests |
| Approved production | Future, separately authorized | Bounded management of approved strategies | Continuing review, revocable mandate and confirmed evidence before expansion |

Return weak candidates to research without rewriting evidence. A changed candidate gets a new version and validation lineage. A failed or expired approval cannot be revived by changing a flag. Mark suspended, rejected, archived and superseded versions distinctly. A halt may be automatic. Expansion, material model changes and unapproved replacement cannot be automatic.

### Registry record

Persist stable ID, immutable version, parent, component type, authoring model, source experiment, hypothesis, implementation revision and build digest, configuration and feature definitions, dependency lock, model identity and settings, prompts, tool permissions, eligible market, execution assumptions, data requirements, risk envelope, tests, full validation history, reviewer identity, timestamps, scope, mandate, expiry, rollback target, retirement reason and known failure regimes. Bind approval to exact version, venue, book, capital mode and permissions. Detect drift before loading or executing. Conflicting reviews fail closed.

Generate a reviewed pull request for new code when the owner authorizes delivery. Include a diff, tests and evidence. Configuration-only variants use a reviewed immutable registry change. Deployment approval and authority to trade are separate decisions. No generated code can modify its own evaluator. The release owner can verify the installed digest and last known good version. Reverting the website cannot revert orders.

### Proposed next-generation screening defaults

These are initial research criteria to calibrate by strategy frequency, never automatic capital authorization. The previous four-week house gate is historical context.

| Criterion | Starting policy |
|---|---|
| Forward evidence | At least 90 days and 100+ closes for active systems. Predeclare evidence requirements for slower strategies. |
| Outcome | Positive after-cost expectancy, profit factor ≥ 1.5, maximum marked drawdown ≤ 10%, Sharpe ≥ 1.5 using documented frequency and assumptions |
| Robustness | Positive under double transaction costs, sensitivity to removal of best trades, worse fills, regime diversity, benchmark and risk-matched comparisons, independent unseen period |
| Operational | Restart, duplicate handling, observation freshness, stale model, failure isolation, stop and recovery tested. No unexplained position or cash discrepancy. |
| Approval | Named human decision recorded separately for each material expansion. A limit cannot be relaxed by a self-authored experiment. |

### Champion and challengers

Example lineage — Liquidity Breakout 3.6 archived as a rollback candidate, 3.7 champion, 3.8 shadow challenger, 4.0 experimental. Compare the challenger with the champion contemporaneously under identical fees and risk. Show “Submit for validation”, “Continue research”, “Compare against production” and “Reject candidate”. Reviewers see complete failed variants, benchmark, uncertainties, known weaknesses and changes. A challenger can win a comparison and still be unsuitable.

For a degradation, block new entries when predefined conditions trigger. Capture outstanding orders, owner of exits, cash reservations and protective instructions. Reconcile venue and internal state, alert the owner, and apply the approved recovery procedure. Switch only to an authorized compatible version. Preserve original history and explicitly transfer responsibility for positions. Resume after health checks and scoped approval. Rehearse rollback in paper mode first.

## 6. Command and managed autonomy

### Two levels of intelligence

Each strategy manages its own signals, exit conditions, diagnostics and approved parameter ranges. At portfolio level, one allocator selects the subset of eligible versions suitable for current conditions. Independent positive signals may be the same underlying bet. Aggregate by asset, correlated group, venue and portfolio. Include pending orders, reconcile opposing signals, net changes before execution and retain per-strategy attribution. A portfolio can allocate zero to every strategy.

| Role | Operating responsibilities |
|---|---|
| AI chief investment officer | Regime assessment, portfolio objectives, selection recommendations, research priorities, approval requests and daily executive briefing |
| AI portfolio manager | Budget allocations, conflict resolution, cash and concentration, permitted rebalancing, risk reduction and strategy status |
| AI market analyst | Volatility, liquidity, sentiment, macro events, changing market conditions and uncertainty |
| AI performance analyst | Attribution, benchmark, degradation alerts, head-to-head results and research requests |
| Independent risk controls | Deterministic final veto over every proposal and escalation. Limits live outside model control. |
| Execution and reconciliation | Single authoritatively leased writer, approved mode only, durable order state, fills, exits and audit. |

**Mandate instead of per-trade approvals.** An approved mandate specifies actor and account, capital mode, exact strategy and model versions, approved markets and venues, capital ceiling, per-position and total limits, exposure groups, leverage/short policy, turnover, liquidity and slippage limits, concentration, loss and drawdown triggers, data freshness, expiry, fallback, permitted adaptations, incident recipients and revocation. Default deny. Evaluate before every consequential action and again before release of a queued intent. Never let cached authority defeat revocation.

**Delegated within that mandate** — analyze, compare, activate eligible strategies, generate proposals, change weights inside bounds, reduce exposure, suspend deteriorating strategies, move to cash subject to controls, manage authorized exits and request research. Labs may design new variants. Command cannot rewrite the strategy it runs.

**Owner only** — approve new strategies and material versions, expand amount or risk, enable leverage or shorts, change production models, prompts or tools beyond approved scope, connect a broker, enable real capital, expand a pilot, approve replacements and revoke credentials or authority. The AI cannot promote itself, raise its budget, approve its own release or bypass hard stops.

**Example status board** — Momentum Breakout active, Mean Reversion standby, Liquidity Expansion active, Volatility Compression watching, Overnight Momentum suspended and Trend Following active. Treat these as explanatory examples. No requirement to operate a fixed number of strategies.

**Continuous improvement** — Production opens research request 472 when three momentum strategies deteriorate during thin markets. Example analysis attributes 68% of deterioration to transaction costs. Labs studies alternative entry filters and holding periods. A later example response shows 184 trials, three screening passes and one independently validated candidate ready for review. Link the request, originating evidence, resulting experiments, reviewer decision, release and subsequent effect. This closes the loop without granting Labs control of Command.

**Morning briefing** — summarize mandate status, net results, market conditions, exposure changes, open positions, active and suspended strategies, unresolved orders, rejected proposals, policy changes, model costs, failed experiments, incidents, pending approvals and next actions. Example counts are 7 of 18 active, two suspended, three awaiting approval, 47 completed experiments and zero incidents. Every number drills into its evidence. Show missing telemetry as unknown. Keep manual pause and revocation visible.

## 7. Technical boundaries

Suggested repository layout, subject to the inventory in the delivery plan. Keep a single product repository unless a demonstrated boundary justifies a split. Use typed versioned contracts shared across divisions. Prefer simple deployable modules to a fleet of small services at the outset.

| Proposed path | Responsibility |
|---|---|
| apps/web | Protected Next.js and TypeScript UI, server authorization and read APIs. Reuse auth only after review. |
| apps/labs | Agent orchestration, tools, replay, Arena, scheduled research, experiments and memory |
| apps/command | Portfolio management, market review, attribution, briefings, shadow and simulated operations |
| packages/core | Pure domain logic, accounting, candles, market rules, sizing and strategies. Extract clean units without legacy initialization side effects. |
| packages/strategy-registry | Versioned artifacts, change sets, mandate bindings and promotion lifecycle |
| packages/validation | Independent scorer, metrics, pre-registered protocols, matched samples and fault injection |
| packages/contracts | Event envelopes, API schemas, generated types and test fixtures |
| infrastructure | Isolated development, staging, recovery, telemetry, limits and promotion runbooks |

Use a fresh namespace such as v2/ during parallel development where legacy names collide. Prefer current supported versions after checking compatibility. Python is the first choice for quantitative work. Consider Rust only for measured bottlenecks. Next.js App Router, TypeScript, React, Tailwind, Lucide, PostgreSQL, Redis and Playwright match existing skills. TimescaleDB is optional after measuring ingestion needs. Evaluate schema migrations and secure authentication separately.

### Minimum persisted model

Use portable stable IDs, UTC exchange and observation times, decimal monetary fields, versioned event payloads, experiment lineage and a monotonic sequence per ledger. Include environment and book scopes in uniqueness and access checks.

- Experiment, arm, run, time window, point-in-time universe, snapshot, venue model, fee schedule, inference budget and random seed.
- Provider call, model version, tool invocation, latency, outcome, tokens and attributed cost. Persist sanitized responses and prompt hashes for deterministic replay.
- Hypothesis, variant, trial, lesson, policy revision, input snapshot, decision, rationale, rejection, proposed order, authorization, fill, posting, position, marked equity, incident, operator action and evaluation.
- Candidate, validation artifact, reviewer, approval, release, mandate, scope, revocation, research request and briefing. Preserve who changed what and when.
- Durable idempotency key per event, correlation ID across stages and causal parent. Commit changes and outbound work together. Use Redis for dispatch or caching with durable reconciliation from the primary store. One book cannot spend another book's funds. A queue retry cannot manufacture a trade.

### Infrastructure

Reuse the Proxmox estate, domain, Cloudflare, HAProxy, monitoring and blue/green web pattern only where they pass review. Existing documentation maps web CT137/138, port 3001, shared PostgreSQL and CT100 bot processes. Snapshot says green was active and blue standby. Verify active routing at deployment time. DNS and reverse proxy need no changes for path-based navigation. A future labs.quantshift.io shortcut can redirect to /labs after authorization.

Separate research compute and queues from Command. A shared PostgreSQL host with separate databases, scoped users and resource isolation is reasonable if tested. Use independent credentials, no shared production environment files, isolated backups and restore drills. Evaluation consumes controlled snapshots. Command consumes reviewed artifacts via the registry. Enforce read-only, delayed or point-in-time market interfaces as the protocol requires. Restrict worker connectivity and model costs. No new hardware purchase is implied.

| Early sizing estimate for external inference | vCPU | RAM | Disk |
|---|---:|---:|---:|
| Research worker LXC | 4 | 8 GB | 40 GB |
| Simulation and backtest LXC or VM | 8 | 16 GB | 100 GB |
| Dedicated Redis | 2 | 2 GB | 10 GB |
| Total before database and backups | 14 | 26 GB | 150 GB |

Measure available CPU, memory, storage, data retention, backup size, concurrency, latency and venue rate limits first. GPU or local inference needs its own sizing. Start small. Keep isolated compute limits so a research burst cannot starve the operator UI or protective management.

### Operating safeguards

Expose health and alerting for stale inputs, time drift, job lag, last successful decision, missing fills, exposure, drawdown, cost exhaustion, approval expiry, stale positions, inactive strategies, database recovery and event lag. Exercise replay after restart and test independent stop paths. Distinguish a healthy idle worker from a failed strategy or unavailable market. Maintain one active writer per book with fencing against split brain. Never start the legacy standby bot as a shortcut.

Historical design references include [FINRA Notice 15-09](https://www.finra.org/rules-guidance/notices/15-09) for staged controls and [Alpaca paper trading](https://docs.alpaca.markets/us/docs/paper-trading) for fill limitations. Use these as engineering background. Assess any eventual real-capital obligations and broker terms separately before activation.

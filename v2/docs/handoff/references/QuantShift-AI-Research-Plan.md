# QuantShift | Autonomous AI research plan

**23 December 2026 · Simulation only · Design and Cursor handoff**

Can an AI that chooses what to study, changes its own trading strategy and manages a simulated portfolio outperform the same AI with a fixed mandate? Can it explain its failures well enough to improve on new data?

Give the AI control over research and portfolio decisions. Keep the clock, market history, simulated exchange, accounting, trial register and scoring independent. A portfolio can go to zero. A failed experiment stays in the results.

## What QuantShift already does

Reviewed the local heybearc/quantshift checkout at a4a0694, including the current working notes. The notes identify 9fa1103 (v1.24.1) as deployed. Runtime state and returns were not independently verified. File references below are relative to the repository root.

| Evidence | What it means for the experiment |
|---|---|
| `packages/core/src/quantshift_core/shadow_book.py` — build_sheet, ask_model, _instructions | The model sees up to 12 equity or 20 crypto movers plus available holdings. It receives selected price and trend features, cash and positions. A fresh prompt asks for buy, sell or hold. There is no research tool or history of prior hypotheses in the prompt. |
| `apps/bots/run_bot_v3.py` — shadow_limits and `shadow_book.py` — apply_rails | Crypto gets two new entries per bar with a four-bar minimum hold. The prompt mentions a trend reversal exception, but the time check receives no trend override. Keep this behavior frozen in the comparison arm. |
| `shadow_book.py` — _decide_once, apply_fills, apply_rails | The same closing price informs a decision and prices the fill after the reply arrives. Holds are skipped. A decision can be accepted and then receive no fill if there is no price. Record intent, rejection and execution separately. |
| `apps/web/lib/honest-evaluation.ts` and `apps/web/app/api/bot/evaluation/route.ts` | The scorer deducts estimated costs on closes. The AI trades on gross balances. The current comparison pools venues and uses dollars per close after 10 AI closes. It can favor a smaller loss. Its query has a start date but no end cutoff. Give research its own fixed time window and capital base. |
| `packages/core/src/quantshift_core/strategy_learner.py` and `strategy_contest.py` | Reuse ideas for testing settings on later data and logging alternative signals. Keep the research agent separate from any existing automation that changes active strategies. |

**Reproduced locally.** All 17 tests in test_shadow_book.py and test_ai_house_book.py passed. With model replies stubbed and persistence disabled, a $10,000 test account bought five units at $100, held at $100.40 and sold at $101. The Python ledger finished at $10,005. The hold left no accepted or rejected record. The TypeScript scorer gave the identical $5 gross gain a net result of −$1.03 on Coinbase and +$0.98 on Kraken under the repository’s 60 and 40 basis point per-side assumptions. These rates are test assumptions, not verified exchange fees. Use this fixture as a regression test.

## First experiment

Start with one Coinbase spot universe, long or cash, using the existing feed. Create independent $10,000 portfolios starting flat at the same instant. All participants receive the same point-in-time market feed, venue rules and fill engine. Use a frozen copy of each existing decision policy, never the active book’s orders or balance. Record fees, quote coverage and data gaps. Do not pool results with equities or Kraken.

| Portfolio | Decision rights | Question |
|---|---|---|
| Cash and buy-and-hold BTC, separately | No model. Apply the same trading costs to the BTC benchmark. | Did trading add anything beyond staying flat or holding the market? |
| House rules | Frozen version of eligible Coinbase rules | What does the existing strategy earn under the new simulator? |
| Current AI | Existing shortlist, prompt, timing and limits | What does the existing AI policy earn under those same conditions? |
| Autonomous AI, fixed policy | Select the watchlist, timing, sizing, exits and risk limits once during development. Freeze the policy before evaluation. | Does giving AI control over the initial strategy help? |
| Autonomous AI, adaptive policy | Start from the same AI-authored policy. Review past results, design tests, revise or retire strategies and reallocate capital without human approval. | Does continuing to research and adapt improve the result? |

Use the same model version, input access, initial policy and inference budget for the two autonomous portfolios. The fixed version may react to new observations under its written policy. Only the adaptive version can revise that policy. Keep model calls and cost attributable to each portfolio. Compare the two autonomous portfolios first. Comparisons with current AI also change inputs and limits, so they cannot isolate the effect of learning.

**Separate $120 challenge.** Start one fresh $120 portfolio for each scheduled eight-hour session on the same feed. Let the AI choose concentration, trade frequency and whether to sit out. Use realistic order minimums and finite cash. Keep every session, including failures and no-trade days. Publish the median, worst, best, fraction profitable and loss distribution. Never select a highlight as the headline. This tests small-account behavior on Coinbase. A new-token DEX experiment would require a separate market feed and execution model.

## Give AI a research loop

1. **Observe.** Expose timestamped prices, volume, spreads and depth where captured, net cash, open risk, past decisions and realized outcomes. Declare missing fields. Allow requests for historical slices only through the simulated clock.
2. **Propose.** Before a trial, save the hypothesis, mechanism, qualifying universe, entry and exit conditions, invalidation condition, sizing, test horizon, comparison and rejection criterion. Allow a deliberate decision to stay in cash.
3. **Test.** Permit bounded read-only data queries and replay of declarative strategy definitions against prior data. Track all variants and failed trials. Avoid arbitrary code execution, unrestricted networking and access to repository or deployment credentials.
4. **Decide.** Return a validated plan with target weights, order conditions, expiry, review time and concise rationale. The AI may set its own portfolio limits within simulated venue rules. Policies apply only to future events. A policy change creates a new version and carries forward cash, open positions and losses.
5. **Review.** At the next review, compare predicted and actual outcomes. Diagnose selection, timing, execution cost and sizing separately. Retain, revise or retire the hypothesis and record the evidence. Save the decision before subsequent returns are visible.

Example research question the AI could choose on its own — “Do high-volume breakouts still pay after fees when spreads widen?” It can define thresholds, test older periods, reject the idea or try it prospectively. The evaluator independently scores what happened. No trade quota.

## Build the independent simulator first

- **Isolation.** Use a standalone process, dedicated test storage and recorded or read-only market events. No broker client, trading keys, wallet, signing route, order endpoints or writes to existing bot tables. No dependence on CT100 or CT101. Preserve D-QS-035 through D-QS-037 and the Dec 18–Jan 15 house validation. Start with an offline model stub. Any later model access goes through a budgeted inference interface.
- **Time.** Store market event time, time received, decision start and finish, eligible order time and fill time in UTC. Require the first executable price strictly after decision completion and modeled submission latency. With only bars, use the first subsequent open whose timestamp is strictly eligible and flag it as low fidelity. Never fill at the close the AI just observed. Expire stale orders and flag missing marks instead of silently using entry.
- **Accounting.** Enforce minimums, available funds, precision, spread, liquidity, fees and partial fills. Reserve room for fees before sizing. Debit fees immediately. Track gross P&L, trading costs, net liquidation equity and model/data spend separately. Do not subtract the same costs again in the web scorer. Mark open positions at executable exit prices and include estimated exit fees once.
- **Audit.** Persist run ID, parent policy, model and prompt versions, snapshot ID, input cutoff, decision, reason, expected horizon, submitted order, rejection or expiry, fills and resulting equity. Distinguish explicit hold, no opportunity, missing data, model timeout and invalid reply. Store a concise rationale, never private model reasoning. Replaying saved decisions must reproduce the same book without another model call.
- **Limits.** Bound calls, tokens, runtime, storage and trial count before each run. Record outages and exhausted budgets. Keep deterministic accounting and deadlines running if the model stops responding. No AI can change its history, grant itself funds, reset a loss, inspect future data or modify the scoring code.

## Score the experiment

Use a development period for prompt design and replay, then lock the protocol and run a proposed 30-day forward pilot. Treat that first month as a feasibility check. Replicate on new non-overlapping periods before drawing conclusions. Historical model knowledge can contaminate old replays. Use fresh forward data for the main claim.

- Primary measure — adaptive minus fixed net portfolio return over the same UTC window, including open positions. Report daily paired differences, maximum peak-to-trough drawdown from marked equity, cash exposure, turnover and total fees.
- Secondary measures — performance versus cash, BTC, house and current AI. Show returns after incremental model and data costs as a separate line. Show the top trade’s contribution, outcomes without it and sensitivity to worse fills.
- Inspect concentration and time invested. A larger gain with substantially more exposure or drawdown needs a risk-matched comparison. If estimates are unstable across windows, report inconclusive. Repeating a model on one price path measures model variability, not independent market evidence.
- Freeze the evaluator, window [start, end), model version and comparison rules before the pilot. The adaptive policy can use only observations already available at each decision. Keep a final untouched forward period for checking any winner selected from the pilot. No result authorizes real trading.

## First implementation task for Cursor

> Work in the QuantShift checkout. Read TASK-STATE.md, DECISIONS.md and the current PLAN.md. Preserve local changes. Build only an isolated offline simulation and regression suite under packages/core, using synthetic events and scripted decisions. Do not edit the running bots, change the existing paper gate, call paid models, connect to a database or broker, deploy, or start services. Reuse pure functions only where their assumptions match. Make the new ledger the single source for both model input and reporting. Produce a local comparison report for the fixture below and list remaining gaps. Stop after offline tests.

Acceptance tests for the first change

1. Reconcile a decision followed by eligible quotes of $100 and $101 for five units. Net balances must be $9,998.97 at 60 bp and $10,000.98 at 40 bp, with no other frictions in this fixture. The next decision and report must agree to the cent.
2. A $100 signal followed by a $102 first eligible ask cannot buy at $100. A missing eligible quote expires. A delayed response cannot trade on an earlier bar.
3. Preserve explicit holds and explanations. Distinguish missing prices, malformed output, budget exhaustion and timeouts. Replaying a duplicate event after restart cannot duplicate a fill.
4. Verify an unrealized loss affects drawdown before sale, policy replacement preserves losses, and an empty portfolio stays in cash. Reject orders exceeding cash including fees.
5. Reject future data, exclude events at or after the window end, prevent cross-portfolio writes and run the suite with network access disabled. No new row should reach the house evaluation.

After the fixture passes, add the fixed and adaptive policy runners, then a read-only comparison view showing what the AI tried, why it changed course, what it cost and whether the change helped on subsequent data.

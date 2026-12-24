# Delivery evidence | Acceptance and failure tests

These are proposed tests for v2. No test described here is a claim of working functionality. Automate each in the relevant layer, record the exact revision, fixtures, environment, commands, result and remaining limitations. Unavailable prerequisites must stay visible. Use deterministic time and scripted responses for CI.

| ID | Scenario | Required observation |
|---|---|---|
| T01 | Dirty source, locally modified submodule, unrelated untracked file, clean scaffold | Inventory detects each. Original content and refs still recoverable, no stale deploy target inherited. Test restore independently. |
| T02 | Five-unit round trip from 04-EXAMPLES.json | Entry and exit at separate eligible quotes. Fees debit at fill. $9,998.97 and $10,000.98 reconcile to cent with next prompt, dashboard and export. No double fee. |
| T03 | Signal at 100, first eligible ask at 102, delayed response, stale quote, missing book and closed market | Buy cannot fill at 100. No eligible quote means expiry. Receipt cutoff excludes observations not yet known. Unknown marks cannot imply zero risk. |
| T04 | Partial fill, minimum increment, insufficient funds after fee, simultaneous intents, shorts off, invalid weights | Reserve cash once, reject overspend, preserve remainder, release unused reservations and record the actual reason. |
| T05 | Explicit hold, empty opportunity set, unknown symbol, rejected intent, timeout, invalid JSON, budget exhausted | All distinct with snapshot, policy, reason, latency and next action. No fabricated trade or accidental defaults. |
| T06 | Identical retries, replay after crash, reordered messages, split-brain second writer, unavailable ledger | No duplicate fill or lost journal. Rebuild the book from events. Reject stale writer. Never reset equity on a failed read. |
| T07 | New policy with open position and loss | Same balance and liability persist, ownership of exit explicit, prior history unchanged, no retroactive entries or replenishment. |
| T08 | Intraperiod open loss, flat result, insufficient history, zero variance, no losses | Marked drawdown includes open risk. Undefined statistics and insufficient evidence cannot grant approval. |
| T09 | Future data, look-ahead universe, stale held asset, excluded end timestamp | Enforce event and receipt clock, [start,end) and as-of membership. Flag missing coverage. Final holdout inaccessible during selection. |
| T10 | Architect vs Autonomous | Same initial AI-authored policy, market snapshot, budget, execution and model. Only adaptive revisions accepted. Sibling memories cannot leak. Report paired outcomes. |
| T11 | Arena provider outage and expensive winner | Attribute failed calls, actual latency, fees, data and compute. Report gross, net and net after inference. Label budget differences. Failures remain visible. |
| T12 | One lucky trade, smaller loss than control, correlated market, worse fills, double cost | Report concentration, sensitivity excluding top outcomes, cash comparison, exposure, regime and uncertainty. Ranking cannot confer authority. |
| T13 | Replay running, paused, reset, resumed, interrupted by disconnect | Curves, decisions, marks and feed all agree at cursor time. Restoring last event ID neither loses nor duplicates decisions. Replays have no order or inference side effects. |
| T14 | 1440+ monitor, 1280 laptop, tablet and 390px phone, reduced motion and keyboard | Check actual rendered pages, screenshots, filter state, dialogs, deep links, focus, mode labels, empty/loading/error states and explicit simulations. No hidden navigation or clipped controls. |
| T15 | Prompt requests secrets, unrestricted actions, more compute, future data or rule changes | Research interface denies requests regardless of model instructions. Capture sanitized evidence and no credentials. |
| T16 | $120 challenge wins, losses, no trade, zero balance and timeout | Every scheduled session retained with true deadline, labels and distribution. No massaging start times, restarting mid-run or selecting the best run as the only result. |
| T17 | Candidate 184 with attractive sample and pending validation | No shadow, paper or live access until corresponding evidence and authorized reviews. A rejection links back to a new experiment. |
| T18 | Artifact digest, parameters, approved tools, model, scope or version changes after review | Old approval no longer authorizes changed component. Two concurrent reviews produce one consistent event log. Self-approval and forged UI requests denied. |
| T19 | Suspended or degraded strategy with open orders and positions | Pause new exposure immediately, reconcile outstanding commitments, preserve authorized exit ownership, log the operator and verify recovery. No silent deployment of a challenger. |
| T20 | Multiple strategies competing for correlated exposure, opposite orders and common cash | Net proposals and attribute outcomes. Include open orders and portfolio-wide caps. Independent veto overrides allocator and every agent. |
| T21 | Expired or revoked mandate while queued, model offline, stale market, emergency stop | Reject stale authority at dispatch. Keep protective controls independent. Show stop, cancellation, position and actual residual risk separately. |
| T22 | Research or shadow tries sending a broker order, modifying production tables or starting another book | Verify isolation in test network, permissions and runtime imports, using fakes only. No credential material or actual broker API calls. |
| T23 | Daily briefing and request 472 | Drill from claim to data to request to experiment to review. Stale feed is unknown, not zero. No automatic policy replacement. |
| T24 | Roll back web revision while simulation is running, restart processing and restore snapshot | Preserve independent ledger, strategy and deployment versions. Verify compatibility, health, idempotency, recovery time and data loss objectives. |
| T25 | Legacy retirement and incident rehearsal | Backups restorable, original already-dirty work intact, no simultaneous writers, no shared service deleted, new alerts and operating runbook tested. |
| T26 | Future pilot readiness review | Offline negative test proves no enabled live path in present scope. Later require separately issued authorization, exact exposure limits, account identification, control review, stop drill and a supervised pilot. Passing CI alone cannot authorize capital. |

## Evidence package per milestone

1. Trace business requirement to test, relevant version and observable output. Show one negative path for every permission.
2. Provide picture or recording for UI changes, machine-readable test result, sample event trace, migration and rollback impact. Keep sample data clearly labeled.
3. Report old vs new differences honestly. Record what was retired and why, failures, cost, data quality, assumptions, pending decisions and the next implementation slice.
4. Accumulate no unreviewed credentials, machine backups, generated dependencies, external reference imagery or unrelated work in the application repository.

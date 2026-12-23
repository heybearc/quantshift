# v1 disposition for QuantShift v2

Owner decision: QuantShift is pre-production. Build a clean v2. Archive v1 later, after a verified recovery point. Do not finish the legacy paper window as a v2 requirement.

| Disposition | v1 evidence | v2 action |
|---|---|---|
| Keep | Atom identity, simulation-mode defaults, one writer per book, no AI broker orders, operator auth/audit after review | Carry lessons and later reuse reviewed auth |
| Refactor | Candle helpers, indicators, sizing, selected strategy classes, honest-evaluation math | Extract pure units behind new fixtures |
| Replace | `shadow_book.py`, `ai_house_book.py`, coupled bot startup, dual scorers, client-only route guards, Prisma trading schema | New clock, causal fills, append-only ledger, governed registry, Labs/Command UI |
| Archive later | Full v1 app, old URLs, paper-window gate, dollars-per-close contest, broker executors in Labs | Keep read-only history. Do not import v1 P&L as v2 balances |

## Confirmed v1 defects that v2 must not inherit

- Shadow fills can use the same last price that informed the decision.
- Holds can disappear from accepted and rejected arrays.
- Missing marks can fall back to entry price.
- AI house-book sync infers trades from ledger diffs and ignores same-side quantity changes.
- Display fee helpers do not charge the AI cash balance.
- Evaluation queries can start at the paper window without an enforced end.

## Isolation

v2 uses `/Users/cory/Projects/quantshift-v2` and the `v2/` namespace. It must not share v1 queues, ledgers, broker credentials, or STANDBY hosts.

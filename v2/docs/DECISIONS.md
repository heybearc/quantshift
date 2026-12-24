# QuantShift v2 decisions

## D-V2-001: Isolated worktree and namespace

- Decision: Implement v2 on `feature/v2-offline` in `/Users/cory/Projects/quantshift-v2`, under `v2/`.
- Why: Preserve the dirty v1 checkout and keep old processes from sharing new ledgers.
- Do not: Reset the original checkout, overwrite `.cloudy-work`, or deploy v2 to CT137/138/100.

## D-V2-002: Simulation only

- Decision: The default executable target is offline simulation. No broker import, paid model call, or live capital path.
- Why: Owner direction and the handoff both forbid capital-enabled work.

## D-V2-003: One net ledger

- Decision: Fees debit at fill. The same net cash feeds the next decision, the dashboard, and the export.
- Why: v1 scored fees after the fact while the AI book stayed gross.

## D-V2-004: No auto-deploy on this branch

- Decision: `.no-auto-deploy` is present on the v2 worktree until a dedicated v2 STANDBY target exists.
- Why: Current QuantShift STANDBY is a v1 host.

## D-V2-005: Auth reuse deferred

- Decision: The first Labs terminal runs as a local simulation shell. v1 auth is not copied until reviewed.
- Why: UI visibility is not authorization, and the first slice must stay offline.

## D-V2-006: Scripted research loop

- Decision: QS-04 uses a scripted model, a frozen research charter, and tools that see only the run clock. Architect and Autonomous start from the same AI-authored policy. Only Autonomous may revise, and only for later events.
- Why: The first research comparison has to isolate adaptation from a changed model, budget, snapshot, or fill engine.
- Do not: Call a paid provider, leak sibling memory, or treat a smaller loss as authority.

## D-V2-007: Scripted experiment slate

- Decision: QS-05 runs six equal-start $10,000 Coinbase books, a separate $120 Moonshot, and scripted Arena adapters. Market ingestion is read-only fixture data. The prospective pilot freezes the protocol before enrollment and keeps the holdout closed.
- Why: The first experiment slate has to keep ledgers, protocols, and provider costs separate. A rank cannot authorize Command.
- Do not: Call a paid provider, mix Moonshot into the $10,000 rank, restart a Moonshot session, or treat a Classic comparison as proof of adaptation.

## D-V2-008: Scripted governance registry

- Decision: QS-06 keeps an immutable component registry. Candidate 184 can show an attractive sample and still stay blocked until independent validation and scoped owner approval. Approvals bind to digest, parameters, tools, model, scope, and version. A suspended champion pauses new exposure, keeps exit ownership, and cannot be replaced by a silent challenger.
- Why: Eligibility is distinct from activation, and a research actor cannot validate or approve its own work.
- Do not: Grant shadow, paper, live, or Command access from sample rank. Do not treat a challenger lead as suitability. Do not enable live capital.

## D-V2-009: Scripted Command desk

- Decision: QS-07 runs a simulation Command desk. A draft mandate is default deny with max live capital 0.00. Approved Classic and momentum versions can enter shadow, then paper. Arbitration nets correlated and opposite proposals. Independent risk veto overrides the allocator. Revoked or expired mandates fail at dispatch. Request 472 can ask Labs for research and cannot replace Command policy.
- Why: Command operates inside owner mandates. Eligibility is still distinct from live capital.
- Do not: Allocate candidate 184 while validation is pending. Do not start live capital. Do not let Labs rewrite the strategy Command runs.

## D-V2-010: Scripted operations desk

- Decision: QS-08 records security identities, restore drills, reliability, CT209/CT210 rollout targets, and a retirement rehearsal. Runtime identities fail closed. A web rollback cannot rewrite the ledger. Passing CI cannot authorize capital. Live capital stays 0.00.
- Why: Operational readiness has to prove restore, isolation, and retirement without opening a live path.
- Do not: Start live capital. Do not start CT101. Do not deploy parked v1 onto CT209/CT210. Do not delete v1 containers or shared services.

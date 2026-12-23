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

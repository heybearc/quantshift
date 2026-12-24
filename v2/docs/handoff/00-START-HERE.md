# QuantShift | Cursor rebuild brief

**Owner** Cory Allen · **Project** heybearc/quantshift · **Baseline** 23 December 2026 · **Status** Ready for design and implementation planning

## Owner decision, applied last

QuantShift is pre-production. Rebuild the platform around human-governed autonomous portfolio management. Preserve good pieces where they earn their place. Replace or archive the rest. Cory accepts archiving the entire old app if necessary. Reproducing v1 screens, maintaining legacy interfaces and finishing its paper validation window are not requirements. The existing green website and paper processes explain the old use of “LIVE”. They do not establish that the product is in production or that real trading is authorized.

Build the complete product described here. A dashboard reskin, another set of strategies or an isolated Labs add-on would miss the objective. The new platform must be able to research, test, govern, operate, observe and retire strategies through one coherent lifecycle. The owner manages mandates and approvals. The AI manages all eligible strategies inside those mandates and can sit entirely in cash.

## How to use this package

1. Read this brief and [the complete specification](01-REBUILD.md). The latest owner decision above takes priority over assumptions in earlier artifacts. Keep every requirement traceable to [the delivery checklist](02-DELIVERY.md).
2. Read [the original research plan](references/QuantShift-AI-Research-Plan.md). Preserve the accounting fixture, independent comparisons, trial design and audit requirements. Its old paper-window preservation language and first-task stopping point belong to the earlier incremental plan. Replace those with the clean rebuild sequence in this handoff.
3. Inspect the [interactive Labs prototype](references/QuantShift-Labs.html) and [source visual reference](references/X-dashboard-reference.webp). These are private design references. Keep their sample results out of real scorecards. Rebuild the UI in maintainable components. Review [the design and route inventory](03-INTERFACE.md).
4. Use [the protocol fixtures](04-EXAMPLES.json) and [the acceptance tests](05-ACCEPTANCE.md) when implementing. All data in the fixtures is synthetic. The original external reference is credited in the design document.
5. Use [the Cursor prompts](06-CURSOR-PROMPTS.md) to begin and resume. The new backlog and checkpoints should outlive any single chat. The bundled checksums cover the package as delivered.

## Scope of the handoff

This handoff transfers the design. It does not start a rollout, archive a working tree, authorize a broker connection, grant trading authority or authorize new spend. Treat the initial handoff as documentation and planning only. The implementation roadmap covers the full rebuild. The default executable target is offline simulation, then controlled forward research and paper operation. Any future live pilot requires a separate explicit owner decision and separately provisioned capability.

Use the existing repository as the default home. Create a clean v2 application boundary on an isolated feature branch or worktree when implementation starts. Keep the old implementation available for comparison until its inventory, recovery point and replacement checks are complete. Choose a fully fresh scaffold if easier. No requirement to carry dead dependencies, deployment assumptions or historical database structure into the new system. Keep the historical evidence, preserve unrelated local work and manage the retirement of any running v1 workloads separately.

## Definition of success

Cory can view one decision from first observation through hypothesis, replay, forward test, governance, delegated allocation, risk approval or denial, simulated execution, net ledger and next-day learning. He can see what improved, what failed, what changed, what it cost, who authorized it and how to stop it. Every headline figure drills into the underlying events. The same workflow works when the result is a loss, a timeout, an empty market or a suspended strategy.

# Cursor kickoff and continuation

## Handoff now — first message

Use the folder containing this file as the complete QuantShift rebuild handoff. You are the lead product architect and implementation partner for Cory Allen in heybearc/quantshift. Cory confirmed this product is pre-production. Design a clean v2 around Labs, Governance and Command. Archive v1 when safe, retain only proven components, and do not constrain v2 to legacy screens, the old schema, services or the old paper validation schedule.

Read 00-START-HERE.md first, then 01-REBUILD.md through 05-ACCEPTANCE.md. Review the original plan, HTML prototype and X image under references. Inspect the current repository and its rules. Resolve conflicts in favor of Cory's latest pre-production rebuild decision. Preserve unrelated and uncommitted work, including nested repository changes. Treat the X demonstration as illustrative. All new trading remains simulated.

This first turn is a read-only planning handoff. Do not implement, edit, archive, commit, push, deploy to standby or live, touch services, connect brokers, call paid research APIs or run agents against markets in this turn. Return a concise understanding of the end state, a v1 keep/refactor/replace/archive matrix, a staged branch and recovery plan, a traceable backlog QS-00 through QS-09 including T01–T26, and the first offline slice with concrete files and tests. Report actual scope conflicts, assumptions and missing inputs. Preserve this full handoff as the reference across sessions.

## Implementation kickoff — use when starting the rebuild

Implement QS-00 through QS-03 in order using the full QuantShift handoff. This turn is local, isolated and simulation only. Do not auto-commit, push, deploy or call external services in this turn. Work on an isolated v2 branch or worktree after confirming the source inventory and restoration plan. Preserve local edits and the original v1 tree. Create durable architecture decisions, a v2 implementation checklist and a run log. Use the existing repository conventions where compatible with the redesign. Never put private design references, machine snapshots or secrets into the published web bundle.

Start with failing tests for T02–T08. Implement a deterministic, independently scored simulator, causal fills, costs, recovery and immutable journal. Use scripted responses and fixtures. Port the terminal design into maintainable, responsive components and drive it from actual synthetic events. No hardcoded winning chart or pretend live system. Show the accounting fixture loss and rejection paths. Verify each acceptance target. Continue through all independent work in this scope, then summarize evidence, blockers, changed files and next checkpoint.

## Continue a later milestone

Read the current handoff, repo decisions, v2 checkpoint and completion evidence. Identify the earliest unfinished dependency in 02-DELIVERY.md. Implement that milestone with the corresponding 05-ACCEPTANCE.md tests and prove the result. Keep work local and simulation-only in this turn. No auto-commit, push, deployment, paid provider use, external orders, live keys, deletion or service changes in this turn. Keep the owner in control of releases and mandate transitions. Record decisions, operational impacts, test outputs and open risks. Do not treat optional future capital as a development dependency.

## Review checkpoint

Review the current diff and evidence as an independent evaluator. Focus on time leakage, silent score inflation, fees and net equity, allocation and position ownership, invalid model replies, memory contamination, stale or duplicate events, reproducibility, self-approval, capability leaks and UI states that could be confused with real trading. Reconcile the requirements trace, list unresolved defects by severity with exact paths, and state which claims remain unverified. This is a read-only review. No editing, committing, pushing or deploying.

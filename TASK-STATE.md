# QuantShift Task State

**Last updated:** 2026-12-23
**Current branch:** main
**Working on:** QuantShift v2 offline rebuild — QS-00 through QS-03 done locally

---

## Current Task
**QuantShift v2, simulation only.** Owner decision D-QS-038: pre-production clean rebuild. QS-00 through QS-03 are implemented locally on `feature/v2-offline` in `/Users/cory/Projects/quantshift-v2` and are not committed. The original `main` checkout stays dirty only in the context files this checkpoint commits. Do not start live capital. Do not start CT101. Do not deploy v2 to the v1 blue/green hosts.

### What I'm doing right now
v2 worktree is `feature/v2-offline` with `.no-auto-deploy`. Offline pytest passed 26 tests. Labs terminal was verified at `http://127.0.0.1:3012/labs`. v1 notes still say LIVE green and STANDBY blue are on `9fa1103`; that host state was not rechecked during the rebuild.

### Recent completions
- ✅ 2026-12-23: Recovery point at `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`. v2 worktree created from `a4a0694`.
- ✅ 2026-12-23: Offline simulator, journal, evaluator, and Labs terminal for the accounting fixture.
- ✅ 2026-12-22: `quantshift.io` registrar transfer completed. Registry shows Cloudflare, Inc.

### Next steps
1. In a new chat, continue QS-04 on the v2 worktree: research charter, frozen Architect versus adaptive Autonomous, budgets, and invalid replies. Stay local and simulation-only.
2. Commit the v2 tree on `feature/v2-offline` only when that next slice is ready. Do not deploy it to v1 STANDBY.
3. Leave the running v1 paper processes alone until a separate retirement decision.

## Known Issues
- undeployed work on branch `feature/v2-offline` — local only, `.no-auto-deploy` set, v1 STANDBY is not a v2 target.
- CT101 is not a spare that can take the books.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).

## Exact Next Command
```bash
# New chat. Open /Users/cory/Projects/quantshift-v2 on feature/v2-offline. Continue QS-04. Do not commit, push, or deploy in that turn unless asked. Do not start live capital.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

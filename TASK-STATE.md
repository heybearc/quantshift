# QuantShift Task State

**Last updated:** 2026-12-23
**Current branch:** main
**Working on:** QS-06 is done locally on the v2 worktree; next is QS-07 Command

---

## Current Task
**QuantShift v2, simulation only.** D-QS-041: v1 is parked and `quantshift.io` serves v2 on CT209/CT210. Hosted Labs remain `feature/v2-offline` at `58cf89b` (QS-00 through QS-04 plus the Labs stack upgrade). QS-05 and QS-06 are implemented locally on `/Users/cory/Projects/quantshift-v2` and are uncommitted. Hosts pull that branch into `/opt/quantshift`. Do not start live capital. Do not start CT101. Do not deploy v1 `main` onto the v2 hosts.

### What I'm doing right now
QS-06 governance is verified locally: immutable registry, candidate 184 blocked while validation is pending, approval binding, champion/challenger, suspend, and rollback. Pytest 58 passed. Local Labs on port 3012 served Governance, candidate 184, validation, registry, promotions, Reset, and Replay. `.no-auto-deploy` is set, so QS-06 is not committed, pushed, or deployed. Next slice is QS-07 Command.

### Recent completions
- ✅ 2026-12-23: QS-06 governance done locally on `feature/v2-offline`. Candidate 184 stays blocked, T17–T19. Pytest 58 passed. Not committed or deployed.
- ✅ 2026-12-23: QS-05 experiments done locally on `feature/v2-offline`. Six $10,000 books, separate $120 Moonshot, scripted Arena, T10–T16. Pytest 46 passed. Not committed or deployed.
- ✅ 2026-12-23: CT209 and CT210 now serve Labs `58cf89b` on Next.js 16.5.3, React 19.3.1, and Tailwind 4.3.5. node_exporter and Alloy are active. Reset and Replay completed on LIVE.
- ✅ 2026-12-23: CT209 and CT210 upgraded to Ubuntu 26.04.1 LTS, Node 26.15.1, npm 11.21.3, and PM2 7.1.4. `/labs` returned HTTP 200 on apex, blue, and green.
- ✅ 2026-12-23: Parked v1 and pointed `quantshift.io` at v2. CT100/101/137/138 are off.
- ✅ 2026-12-23: v1 backup gates passed. Dump, snapshots, PBS archives, private env copies, and restore drill are in the private recovery folder.
- ✅ 2026-12-23: Live v2 test site at `https://v2.quantshift.io` on dedicated CT209/CT210. Apex later moved to v2 under D-QS-041.
- ✅ 2026-12-23: Apex `/labs` verified in the browser. Reset and Replay completed. Research, Governance, and Command returned HTTP 200.
- ✅ 2026-12-23: Pushed `v1-final` (`9fa1103`) and `archive/v1` (`4c8f0de`).
- ✅ 2026-12-23: Recovery point at `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`. v2 worktree created from `a4a0694`.
- ✅ 2026-12-23: Offline simulator, journal, evaluator, Labs terminal, and QS-04 research loop.
- ✅ 2026-12-22: `quantshift.io` registrar transfer completed. Registry shows Cloudflare, Inc.

### Next steps
1. Continue QS-07 Command on the v2 worktree. Stay simulation-only.
2. QS-05 and QS-06 remain uncommitted on `/Users/cory/Projects/quantshift-v2`. `.no-auto-deploy` is set.
3. Do not deploy v1 `main` onto CT209/CT210.
4. Level C deletion of parked v1 containers and the old database waits for a later decision.

## Known Issues
- undeployed work on branch `feature/v2-offline`: QS-05 and QS-06 are local and uncommitted on `/Users/cory/Projects/quantshift-v2`. Hosted STANDBY/LIVE still serve `58cf89b`.
- v2 hosts CT209/CT210 run `/opt/quantshift` at `feature/v2-offline` `58cf89b` on Ubuntu 26.04.1 LTS, Node 26.15.1, and Next.js 16.5.3.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Homelab-blue-green MCP reports LIVE GREEN CT210 and STANDBY BLUE CT209 healthy.
- v1 containers are powered off, not deleted.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).

## Exact Next Command
```bash
# Continue QS-07 on /Users/cory/Projects/quantshift-v2 (feature/v2-offline). Stay simulation-only. Do not start live capital. Do not deploy v1 main onto CT209/CT210.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

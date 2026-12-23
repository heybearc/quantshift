# QuantShift Task State

**Last updated:** 2026-12-23
**Current branch:** main
**Working on:** v1 is parked; quantshift.io now serves v2 on the current stable stack

---

## Current Task
**QuantShift v2, simulation only.** D-QS-041: v1 is parked and `quantshift.io` serves v2 on CT209/CT210. QS-00 through QS-04 plus the Labs stack upgrade are on `feature/v2-offline` at `58cf89b`. Hosts pull that branch into `/opt/quantshift`. Do not start live capital. Do not start CT101. Do not deploy v1 `main` onto the v2 hosts.

### What I'm doing right now
v1 is parked: CT100/101/137/138 are off. `https://quantshift.io/labs` serves v2. LIVE is CT210, STANDBY is CT209. Both hosts run Ubuntu 26.04.1 LTS, Node 26.15.1, Next.js 16.5.3, React 19.3.1, node_exporter 1.13.1, and Grafana Alloy 1.23.0. GitHub repo, database `quantshift`, snapshots, and PBS archives are kept.

### Recent completions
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
1. Continue QS-05 on the v2 worktree. Stay simulation-only.
2. Verify releases on STANDBY with `deploy_to_standby quantshift` after pushing `feature/v2-offline`.
3. Do not deploy v1 `main` onto CT209/CT210.
4. Level C deletion of parked v1 containers and the old database waits for a later decision.

## Known Issues
- v2 hosts CT209/CT210 run `/opt/quantshift` at `feature/v2-offline` `58cf89b` on Ubuntu 26.04.1 LTS, Node 26.15.1, and Next.js 16.5.3.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Homelab-blue-green MCP reports LIVE GREEN CT210 and STANDBY BLUE CT209 healthy.
- v1 containers are powered off, not deleted.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).

## Exact Next Command
```bash
# Continue QS-05 on /Users/cory/Projects/quantshift-v2 (feature/v2-offline). Stay simulation-only. Do not start live capital. Do not deploy v1 main onto CT209/CT210.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

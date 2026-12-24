# QuantShift Task State

**Last updated:** 2026-12-24
**Current branch:** main
**Working on:** v2.0.0 is LIVE; next is QS-07 Command

---

## Current Task
**QuantShift v2, simulation only.** D-QS-041 parked v1. D-QS-046 made `/ship` and `/sync` release v2 Labs on CT209/CT210 from `main`. LIVE is BLUE CT209. STANDBY is GREEN CT210. Both nodes run `3b3ffdb` / v2.0.0. Parked v1 stays recoverable on `archive/v1`, tag `v1-final`, powered-off CT100/101/137/138, and `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`. Do not start live capital. Do not start CT101. Do not deploy parked v1 onto the v2 hosts.

### What I'm doing right now
v2.0.0 shipped and synced. QS-05 experiments and QS-06 governance are on LIVE. Next slice is QS-07 Command: portfolio arbitration, mandate controls, agent roster, executive briefing, and research feedback. Stay simulation-only.

### Recent completions
- ✅ 2026-12-24: `/ship` and `/sync` released v2.0.0. qa-01 Labs gate 18/18 plus 4 generated tests. LIVE BLUE CT209. STANDBY GREEN CT210. GitHub tag `v2.0.0`.
- ✅ 2026-12-24: Ship source is `main`. MCP deploys `/opt/quantshift/v2/apps/web`. Release gate is `scripts/release-test.sh gate|labs`. Cloudy-Work `1b104ac`.
- ✅ 2026-12-24: QS-05 and QS-06 merged to `main` and released. `.no-auto-deploy` removed.
- ✅ 2026-12-23: CT209 and CT210 upgraded to Ubuntu 26.04.1 LTS and Node 26.15.1. Labs moved to Next.js 16.5.3.
- ✅ 2026-12-23: Parked v1 and pointed `quantshift.io` at v2. CT100/101/137/138 are off.
- ✅ 2026-12-23: v1 backup gates passed. Recovery point at `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`.
- ✅ 2026-12-23: Pushed `v1-final` (`9fa1103`) and `archive/v1` (`4c8f0de`).
- ✅ 2026-12-22: `quantshift.io` registrar transfer completed. Registry shows Cloudflare, Inc.

### Next steps
1. Continue QS-07 Command on `main`. Stay simulation-only.
2. Keep v1 recoverable until Level C offboarding.
3. Do not deploy parked v1 onto CT209/CT210.
4. Level C deletion of parked v1 containers and the old database waits for a later decision.

## Known Issues
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- HAProxy LIVE is BLUE CT209. STANDBY is GREEN CT210. Both healthy on v2.0.0.
- v1 containers are powered off, not deleted.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- QuantShift `.cloudy-work` pin is still behind Cloudy-Work `1b104ac`.

## Exact Next Command
```bash
# Continue QS-07 Command on /Users/cory/Projects/quantshift (main). Stay simulation-only. Do not start live capital. Do not deploy parked v1 onto CT209/CT210.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

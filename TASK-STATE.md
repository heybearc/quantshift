# QuantShift Task State

**Last updated:** 2026-12-24
**Current branch:** main
**Working on:** QS-03B Labs restoration planning is recorded; implementation on hold; v2.1.0 LIVE

---

## Current Task
**QuantShift v2, simulation only.** D-QS-041 parked v1. D-QS-046 made `/ship` and `/sync` release v2 Labs on CT209/CT210 from `main`. LIVE is GREEN CT210 on `4bf5673` / v2.1.0. STANDBY is BLUE CT209 on `b2fb59b` / v2.1.0. Parked v1 stays recoverable on `archive/v1`, tag `v1-final`, powered-off CT100/101/137/138, and `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`. Do not start live capital. Do not start CT101. Do not deploy parked v1 onto the v2 hosts.

### What I'm doing right now
QS-03B R2 combined design is approved for planning: A Terminal, B Journal/Ledger, C Observation. Slice 0 and all implementation wait for separate explicit authorization. Event 5 must show cash $9,497 + holdings $500 = equity $9,997, net −$3. Live capital stays 0.00. QS-09 stays out of scope.

### Recent completions
- ✅ 2026-12-24: QS-03B R1 gap assessment and R2 combined design recorded. Hold remains. No implementation.
- ✅ 2026-12-24: `/ship` and `/sync` released v2.1.0. qa-01 full suite 38/38 plus 6 generated tests on STANDBY. LIVE GREEN CT210. STANDBY BLUE CT209. GitHub tag `v2.1.0`. Live path stays disabled.
- ✅ 2026-12-24: QS-08 Operations deployed to STANDBY GREEN CT210 at `f945850`. Pytest 82 passed. Labs Playwright 38/38 on STANDBY. LIVE stays BLUE CT209 on v2.0.0. Live path stays disabled.
- ✅ 2026-12-24: QS-07 Command deployed to STANDBY GREEN CT210 at `c7010db`. Pytest 74 passed. Labs Playwright 29/29 on STANDBY. LIVE stays BLUE CT209 on v2.0.0. Candidate 184 stays blocked. Live capital stays 0.00.
- ✅ 2026-12-24: `/ship` and `/sync` released v2.0.0. qa-01 Labs gate 18/18 plus 4 generated tests. LIVE BLUE CT209. STANDBY GREEN CT210. GitHub tag `v2.0.0`.
- ✅ 2026-12-24: Ship source is `main`. MCP deploys `/opt/quantshift/v2/apps/web`. Release gate is `scripts/release-test.sh gate|labs`. Cloudy-Work `1b104ac`.
- ✅ 2026-12-24: QS-05 and QS-06 merged to `main` and released. `.no-auto-deploy` removed.
- ✅ 2026-12-23: CT209 and CT210 upgraded to Ubuntu 26.04.1 LTS and Node 26.15.1. Labs moved to Next.js 16.5.3.
- ✅ 2026-12-23: Parked v1 and pointed `quantshift.io` at v2. CT100/101/137/138 are off.
- ✅ 2026-12-23: v1 backup gates passed. Recovery point at `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`.
- ✅ 2026-12-23: Pushed `v1-final` (`9fa1103`) and `archive/v1` (`4c8f0de`).
- ✅ 2026-12-22: `quantshift.io` registrar transfer completed. Registry shows Cloudflare, Inc.

### Next steps
1. Wait for Cory’s explicit authorization before QS-03B Slice 0 or any implementation.
2. Follow `PLAN.md`. Stay simulation-only. QS-09 stays out of scope. Do not start live capital.
3. Keep v1 recoverable until Level C offboarding.
4. Do not deploy parked v1 onto CT209/CT210.
5. Level C deletion of parked v1 containers and the old database waits for a later decision.

## Known Issues
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- HAProxy LIVE is GREEN CT210 on v2.1.0 `4bf5673`. STANDBY is BLUE CT209 on v2.1.0 `b2fb59b`. Both healthy.
- Labs terminal Net is cash minus $10,000. At Coinbase event 5 that shows −$503 instead of marked equity −$3.
- QS-03B mockups stay private. Do not copy them into the repo.
- v1 containers are powered off, not deleted.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- QuantShift `.cloudy-work` pin is still behind Cloudy-Work `1b104ac`.

## Exact Next Command
```bash
# Hold. Wait for explicit authorization before QS-03B Slice 0. Stay simulation-only. Do not start live capital. Do not deploy parked v1 onto CT209/CT210. QS-09 stays out of scope.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

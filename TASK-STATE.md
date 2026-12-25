# QuantShift Task State

**Last updated:** 2026-12-25
**Current branch:** main
**Working on:** Live Coinbase public paper feed on STANDBY; LIVE remains v2.3.0; QS-03C still open

---

## Current Task
**QuantShift v2, simulation only.** D-QS-041 parked v1. D-QS-046 made `/ship` and `/sync` release v2 Labs on CT209/CT210 from `main`. LIVE is GREEN CT210 on `cdd5c59` / v2.3.0. STANDBY is BLUE CT209 on `83b46db` with the live Coinbase public paper feed. Parked v1 stays recoverable on `archive/v1`, tag `v1-final`, powered-off CT100/101/137/138, and `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`. Do not start live capital. Do not start CT101. Do not deploy parked v1 onto the v2 hosts.

### What I'm doing right now
STANDBY Labs opens on a live Coinbase public ticker feed. Cash and BTC hold paper books poll 8 USD pairs, including BTC-USD. Recorded tape and constructed TEST-USD fixtures stay labeled. LIVE still serves v2.3.0 recorded paper books. QS-03C motion, Engine Performance, container baseline remeasure, and paid Arena are not in this STANDBY build. Live capital stays 0.00. QS-09 stays out of scope.

### Recent completions
- ✅ 2026-12-25: Live Coinbase public paper feed deployed to STANDBY BLUE CT209 at `83b46db`. Pytest 93 passed. qa-01 Labs gate 52/52. Default run is `live`. BTC hold fills 0.0100 BTC on a later live quote. LIVE remains GREEN CT210 v2.3.0. Not shipped.
- ✅ 2026-12-25: `/ship` and `/sync` released v2.3.0. qa-01 Labs gate 49/49 plus 3 generated tests on STANDBY. LIVE GREEN CT210. STANDBY BLUE CT209. GitHub tag `v2.3.0`. Apex `/api/version` is `quantshift-v2` 2.3.0 simulation. Live path stays disabled.
- ✅ 2026-12-25: Labs paper books replay a recorded Coinbase public tape. Default run is `paper`. BTC hold fills 0.0100 BTC on a later recorded quote. Constructed Coinbase fixture event 5 still shows cash $9,497 + holdings $500 = equity $9,997, net −$3.
- ✅ 2026-12-25: Cory answered the eight R3 decisions and authorized both QS-03C and QS-04B. D-QS-052 records those answers. D-QS-051 hold is superseded.
- ✅ 2026-12-25: R3 read-only gap assessment delivered. Motion prototype inspected in place. Both scenarios and the role-click seek confirmed. No implementation, deploy, feed, model call, spend, or pilot.
- ✅ 2026-12-24: `/ship` and `/sync` released v2.2.0. qa-01 Labs gate 46/46 plus 3 generated tests on STANDBY. LIVE BLUE CT209. STANDBY GREEN CT210. GitHub tag `v2.2.0`. Live path stays disabled.
- ✅ 2026-12-24: QS-03B Labs restoration built and deployed. Pytest 85 passed. Event 5 ledger reconciled on STANDBY before the switch.
- ✅ 2026-12-24: QS-03B R1 gap assessment and R2 combined design recorded. Hold lifted when Cory authorized the build.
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
1. `/ship` the live Coinbase public paper feed only when asked. LIVE stays v2.3.0 until then.
2. QS-03C customer experience stays authorized and unbuilt: event-linked motion, Engine Performance under Session trace, container 2,000-run remeasure.
3. Stay simulation-only. QS-09 stays out of scope. Do not start live capital. Do not start paid Arena until keys and a spend cap exist.
4. Keep v1 recoverable until Level C offboarding.
5. Do not deploy parked v1 onto CT209/CT210.
6. Level C deletion of parked v1 containers and the old database waits for a later decision.

## Known Issues
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- HAProxy LIVE is GREEN CT210 on v2.3.0 `cdd5c59`. STANDBY is BLUE CT209 on `83b46db`. Both healthy.
- QS-03B/R3 mockups and `QuantShift-Motion.html` stay private. Do not copy them into the repo.
- STANDBY Labs still uses continuous atom spin, static role labels, 350 ms replay, and no Engine Performance panel. Those are QS-03C gaps, not shipped work.
- Live paper books advance when Labs or `/api/labs/live` is requested, then every 10 seconds while a live run is open. They pause if nothing is polling.
- The 350 ms replay and demo bundle do not demonstrate autonomous execution.
- Arena stays scripted. Paid model calls stay off until keys and a spend cap exist.
- v1 containers are powered off, not deleted.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- QuantShift `.cloudy-work` pin is still behind Cloudy-Work `1b104ac`. Local submodule content is dirty and was left uncommitted.

## Exact Next Command
```bash
# /ship the live Coinbase public paper feed only when asked. LIVE stays v2.3.0. Stay simulation-only. QS-09 stays out of scope.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

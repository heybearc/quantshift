# QuantShift Task State

**Last updated:** 2026-12-26
**Current branch:** main
**Working on:** v2.7.0 is LIVE. Both nodes are on the 100-pair live feed.

---

## Current Task
**QuantShift v2, simulation only.** D-QS-041 parked v1. D-QS-046 made `/ship` and `/sync` release v2 Labs on CT209/CT210 from `main`. LIVE is GREEN CT210 on v2.7.0 `2ca7e24`. STANDBY is BLUE CT209 `32ff7b0`. Parked v1 stays recoverable on `archive/v1`, tag `v1-final`, powered-off CT100/101/137/138, and `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`. Do not start live capital. Do not start CT101. Do not deploy parked v1 onto the v2 hosts.

### What I'm doing right now
LIVE Labs polls up to 100 liquid Coinbase USD pairs on the live public feed. The live API buffer is 8 MB. Discovery fills pending buys before the next screen and keeps sub-cent entries. Recorded tape stays on 8 pairs. No broker. Live capital stays 0.00. QS-09 stays out of scope.

### Recent completions
- ✅ 2026-12-26: `/checkpoint` recorded LIVE GREEN CT210 `2ca7e24` v2.7.0 and STANDBY BLUE CT209 `32ff7b0`.
- ✅ 2026-12-25: `/ship` and `/sync` released v2.7.0. qa-01 Labs gate 68/68 plus 8 generated tests. LIVE GREEN CT210 `2ca7e24`. GitHub tag `v2.7.0`. Apex `/api/labs/live` is 200 with 100 pairs. Live path stays disabled.
- ✅ 2026-12-25: Live payload and discovery accounting deployed to STANDBY GREEN CT210 `d6a3b06`. Pytest 116. qa-01 Labs 66/66. LIVE remains BLUE CT209 v2.6.0. LIVE `/api/labs/live` is 503 until `/ship`.
- ✅ 2026-12-25: Scaled live feed deployed to STANDBY GREEN CT210 `d040a66`. Pytest 111. qa-01 Labs 65/65. LIVE remains BLUE CT209 v2.6.0.
- ✅ 2026-12-25: `/ship` and `/sync` released v2.6.0. qa-01 Labs gate 63/63 plus 5 generated tests. LIVE BLUE CT209 `e866e74`. GitHub tag `v2.6.0`. Live path stays disabled.
- ✅ 2026-12-25: Discovery paper book deployed to STANDBY BLUE CT209 `72868e5`. Pytest 104. qa-01 Labs 60/60. LIVE remains GREEN CT210 v2.5.0.
- ✅ 2026-12-25: `/ship` and `/sync` released v2.5.0. qa-01 Labs gate 58/58 plus 6 generated tests. LIVE GREEN CT210 `fe9e4e4`. GitHub tag `v2.5.0`. Live path stays disabled.
- ✅ 2026-12-25: `/ship` and `/sync` released v2.4.0. qa-01 Labs gate 52/52 plus 3 generated tests. LIVE BLUE CT209 `8d4c398`. GitHub tag `v2.4.0`. Live path stays disabled.
- ✅ 2026-12-25: v1 paper CDP key installed on CT209 and CT210 as a host secret. Public feed unchanged. Broker remains false.
- ✅ 2026-12-25: QS-03C deployed to STANDBY GREEN CT210 `d308bdb`. Pytest 96. STANDBY Playwright 11/11. GREEN 2,000-run baseline median 0.218 ms, p95 0.395 ms. Visual sign-off pending.
- ✅ 2026-12-25: Live Coinbase public paper feed deployed and shipped. Pytest 93 then 96. Default run is `live`.
- ✅ 2026-12-25: `/ship` and `/sync` released v2.3.0. Recorded Coinbase paper books.
- ✅ 2026-12-25: Cory answered the eight R3 decisions and authorized both QS-03C and QS-04B. D-QS-052 records those answers.

### Next steps
1. v2.7.0 is LIVE on GREEN CT210. Stay simulation-only. QS-09 stays out of scope. Do not start live capital. Do not start paid Arena until a spend cap exists.
2. Keep v1 recoverable until Level C offboarding.
3. Do not deploy parked v1 onto CT209/CT210.
4. Level C deletion of parked v1 containers and the old database waits for a later decision.

## Known Issues
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- QS-03B/R3 mockups and `QuantShift-Motion.html` stay private. Do not copy them into the repo.
- Live paper books advance when Labs or `/api/labs/live` is requested, then every 10 seconds while a live run is open. They pause if nothing is polling.
- Arena stays scripted. Paid model calls stay off until keys and a spend cap exist.
- v1 containers are powered off, not deleted.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- QuantShift `.cloudy-work` pin is still behind Cloudy-Work `1b104ac`. Local submodule content is dirty and was left uncommitted.

## Exact Next Command
```bash
# v2.7.0 is LIVE. Stay simulation-only. QS-09 stays out of scope.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

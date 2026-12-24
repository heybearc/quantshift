---
date: 2026-12-24
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- QS-03B planning is recorded. Implementation is on hold. Stay simulation-only. QS-09 stays out of scope.

### Discoveries / Notes
- 2026-12-24: QS-03B R2 combined A/B/C design approved for planning. Slice 0 remains on hold. Event 5 must show cash $9,497 + holdings $500 = equity $9,997, net −$3. Private mockups stay outside the repo.
- 2026-12-24: LIVE GREEN CT210 is `4bf5673`. STANDBY BLUE CT209 is `b2fb59b`. Both report v2.1.0 simulation.
- 2026-12-24: `/ship` and `/sync` released v2.1.0 from `main` `4bf5673`. qa-01 full suite 38/38 plus 6 generated tests. LIVE GREEN CT210. STANDBY BLUE CT209. Apex `/api/version` is `quantshift-v2` 2.1.0 simulation. Live path stays disabled.
- 2026-12-24: QS-08 Operations deployed to STANDBY GREEN CT210 at `f945850`. Pytest 82. STANDBY Playwright 38/38. Chrome showed https://green.quantshift.io/ops. LIVE stays BLUE CT209. Live path stays disabled.
- 2026-12-24: PLAN.md is now the v2 rebuild handoff (D-QS-048). The old v1 production roadmap is archived. QS-08 is on STANDBY.
- 2026-12-24: QS-07 Command deployed to STANDBY GREEN CT210 at `c7010db`. Pytest 74 passed. Labs Playwright 29/29 on https://green.quantshift.io. LIVE stays BLUE CT209. Chrome showed mandate grant, arbitration, interventions, request 472, Labs Reset to $10000.00, and candidate 184 still blocked.
- 2026-12-24: Checkpoint `29e02f5` is the current STANDBY hash. Chrome confirmed https://green.quantshift.io/ops. LIVE was not switched.
- 2026-12-24: `/ship` and `/sync` released v2.0.0 from `main` `3b3ffdb`. LIVE BLUE CT209. STANDBY GREEN CT210. Apex `/api/version` is `quantshift-v2` 2.0.0 simulation.
- 2026-12-24: qa-01 Labs gate passed 18/18 plus 4 generated tests on STANDBY before the bump.
- 2026-12-24: MCP and Cloudy-Work now pull `main` into `/opt/quantshift/v2/apps/web`. Parked v1 stays on `archive/v1` and `v1-final`.
- 2026-12-24: D-QS-046 records that `/ship` and `/sync` release v2 Labs. Full v1 offboarding waits until v2 is confirmed.

### Decisions to Promote
- Promoted: D-QS-050. QS-03B combined Labs restoration stays on hold until explicit authorization.
- Promoted: D-QS-049. QS-08 operations stay scripted and simulation-only.
- Promoted: D-QS-048. The v2 rebuild handoff is the plan of record.
- Promoted: D-QS-047. QS-07 Command stays scripted and simulation-only.
- Promoted: D-QS-046. QuantShift ship and sync release v2 Labs.

### Blockers / Risks
- QS-03B Slice 0 and implementation wait for explicit authorization.
- Do not start live capital.
- Do not deploy parked v1 onto CT209/CT210.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/labs`
- STANDBY: `https://blue.quantshift.io/labs`
- Release: `https://github.com/heybearc/quantshift/releases/tag/v2.1.0`

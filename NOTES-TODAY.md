---
date: 2026-12-26
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- v2.7.0 is LIVE on GREEN CT210. BLUE CT209 is STANDBY. Stay simulation-only. QS-09 stays out of scope.

### Discoveries / Notes
- 2026-12-26: `/checkpoint` recorded LIVE GREEN CT210 `2ca7e24` v2.7.0 and STANDBY BLUE CT209 `84672de`. Both `/api/version` endpoints report 2.7.0 simulation.
- 2026-12-25: `/ship` and `/sync` released v2.7.0. qa-01 Labs gate 68/68 plus 8 generated tests. Apex `/api/labs/live` is 200 with 100 pairs.
- Live BTC generated test waits for the live fill and pair count before asserting the ledger.

### Decisions to Promote
- Promoted: D-QS-063. v2.7.0 ships the 100-pair live feed and discovery accounting fixes.

### Blockers / Risks
- Live paper books pause if Labs and `/api/labs/live` are idle.
- Do not start paid Arena until keys and a spend cap exist.
- Do not start live capital.
- Do not deploy parked v1 onto CT209/CT210.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/labs` (GREEN CT210, v2.7.0 `2ca7e24`)
- STANDBY: `https://blue.quantshift.io/labs?run=live` (BLUE CT209, `84672de`)
- Release: `https://github.com/heybearc/quantshift/releases/tag/v2.7.0`
- Private motion prototype: `/Users/cory/Documents/ChatGPT/Chief Architect/QuantShift-Motion.html`

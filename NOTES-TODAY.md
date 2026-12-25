---
date: 2026-12-25
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- v2.3.0 is LIVE. Recorded Coinbase paper books shipped. Destination is a live paper lab. Stay simulation-only. QS-09 stays out of scope.

### Discoveries / Notes
- 2026-12-25: R3 read-only gap assessment delivered. LIVE BLUE CT209 and STANDBY GREEN CT210 remain v2.2.0 `5b8535d`. Local `main` is `2c5b463`.
- 2026-12-25: `QuantShift-Motion.html` inspected in place. Coinbase replay and Six-role demo confirmed. Distinctive interaction is role-click seek plus gold spark to stage. Prototype not copied.
- 2026-12-25: v2.2.0 Labs still uses continuous atom spin, static role labels, 350 ms replay, and no Engine Performance panel. Replay and demo bundle are not autonomous execution.
- 2026-12-25: QS-04B building blocks remain scripted. No live feed, paid Arena, or 100-symbol scanner. Mac 5.57 / 6.26 ms baseline was not re-measured.
- 2026-12-25: Coinbase public REST needs a User-Agent. Incomplete candles after capture time are dropped so the tape has no lookahead.
- 2026-12-25: `/ship` and `/sync` released v2.3.0. LIVE GREEN CT210 and STANDBY BLUE CT209 are `cdd5c59`. qa-01 Labs gate 49/49 plus 3 generated tests. Apex `/api/version` is 2.3.0 simulation.
- 2026-12-25: Labs default run is recorded Coinbase paper. BTC hold fills 0.0100 BTC on a later recorded quote. Constructed TEST-USD fixtures stay labeled.

### Decisions to Promote
- Promoted: D-QS-051. R3 planning only; QS-03C and QS-04B stay unauthorized.
- Promoted: D-QS-052. R3 owner answers authorize QS-03C and QS-04B.
- Promoted: D-QS-053. v2.3.0 Labs opens on a recorded Coinbase public tape.

### Blockers / Risks
- Recorded tape is offline replay, not a live market feed.
- Do not start paid Arena until keys and a spend cap exist.
- Do not start live capital.
- Do not deploy parked v1 onto CT209/CT210.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/labs`
- STANDBY: `https://blue.quantshift.io/labs`
- Release: `https://github.com/heybearc/quantshift/releases/tag/v2.3.0`
- Private motion prototype: `/Users/cory/Documents/ChatGPT/Chief Architect/QuantShift-Motion.html`

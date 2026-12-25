---
date: 2026-12-25
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- v2.7.0 is LIVE on GREEN CT210. BLUE CT209 is STANDBY on the same release. Stay simulation-only. QS-09 stays out of scope.

### Discoveries / Notes
- 2026-12-25: `/ship` and `/sync` released v2.5.0. qa-01 Labs gate 58/58 plus 6 generated tests. LIVE GREEN CT210 `fe9e4e4`. Apex `/api/version` is 2.5.0 simulation.
- 2026-12-25: R3 read-only gap assessment delivered. LIVE BLUE CT209 and STANDBY GREEN CT210 remain v2.2.0 `5b8535d`. Local `main` is `2c5b463`.
- 2026-12-25: `QuantShift-Motion.html` inspected in place. Coinbase replay and Six-role demo confirmed. Distinctive interaction is role-click seek plus gold spark to stage. Prototype not copied.
- 2026-12-25: v2.2.0 Labs still uses continuous atom spin, static role labels, 350 ms replay, and no Engine Performance panel. Replay and demo bundle are not autonomous execution.
- 2026-12-25: QS-04B building blocks remain scripted. No live feed, paid Arena, or 100-symbol scanner. Mac 5.57 / 6.26 ms baseline was not re-measured.
- 2026-12-25: Coinbase public REST needs a User-Agent. Incomplete candles after capture time are dropped so the tape has no lookahead.
- 2026-12-25: `/ship` and `/sync` released v2.3.0. LIVE GREEN CT210 and STANDBY BLUE CT209 are `cdd5c59`. qa-01 Labs gate 49/49 plus 3 generated tests. Apex `/api/version` is 2.3.0 simulation.
- 2026-12-25: Labs default run is recorded Coinbase paper. BTC hold fills 0.0100 BTC on a later recorded quote. Constructed TEST-USD fixtures stay labeled.
- 2026-12-25: Live Coinbase public paper feed is on STANDBY BLUE CT209 `83b46db`. Default run is `live`. Pytest 93. qa-01 Labs 52/52. LIVE remains GREEN CT210 v2.3.0.
- 2026-12-25: Live books poll 8 USD pairs with no API key. BTC hold fills 0.0100 BTC on a later live quote. Books advance on Labs or `/api/labs/live` requests and pause if nothing is polling.
- 2026-12-25: `/ship` and `/sync` released v2.4.0. qa-01 Labs gate 52/52 plus 3 generated tests. LIVE BLUE CT209 `8d4c398`. Apex `/api/version` is 2.4.0 simulation.
- 2026-12-25: v1 paper CDP key installed on CT209 and CT210 as a host secret. Labs still uses the public feed. Broker remains false. Key not committed.
- 2026-12-25: QS-03C deployed to STANDBY GREEN CT210 `d308bdb`. Pytest 96. STANDBY Playwright 11/11. GREEN 2,000-run baseline median 0.218 ms, p95 0.395 ms.
- 2026-12-25: QS-03C shipped in v2.5.0 after `/ship` and `/sync`.
- 2026-12-25: `/checkpoint` recorded LIVE GREEN CT210 `fe9e4e4` and STANDBY BLUE CT209 on v2.5.0.
- 2026-12-25: Discovery paper book is on STANDBY BLUE CT209 `72868e5`. Pytest 104. qa-01 Labs 60/60. LIVE remains GREEN CT210 v2.5.0. The recorded tape stayed in cash because no name beat fees and spread.
- 2026-12-25: `/ship` and `/sync` released v2.6.0. qa-01 Labs gate 63/63 plus 5 generated tests. LIVE BLUE CT209 `e866e74`. Apex `/api/version` is 2.6.0 simulation.
- 2026-12-25: `/checkpoint` recorded LIVE BLUE CT209 `e866e74` v2.6.0 and STANDBY GREEN CT210 `088239a`.
- 2026-12-25: Scaled live Coinbase feed is on STANDBY GREEN CT210 `d040a66`. Pytest 111. qa-01 Labs 65/65. LIVE remains BLUE CT209 v2.6.0. STANDBY polled 100 USD pairs. Discovery stayed in cash at $10,000.00. Recorded tape remains 8 pairs.
- 2026-12-25: Live payload and discovery accounting fixes are on STANDBY GREEN CT210 `d6a3b06`. Pytest 116. qa-01 Labs 66/66. LIVE remains BLUE CT209 v2.6.0. LIVE `/api/labs/live` is 503. STANDBY discovery window restarted after the zero-entry book was archived.
- 2026-12-25: `/checkpoint` recorded LIVE BLUE CT209 `e866e74` v2.6.0 and STANDBY GREEN CT210 `20869aa`. STANDBY live API is 200 with 100 pairs. LIVE `/api/labs/live` remains 503 until `/ship`.
- 2026-12-25: `/ship` and `/sync` released v2.7.0. qa-01 Labs gate 68/68 plus 8 generated tests. LIVE GREEN CT210 `2ca7e24`. Apex `/api/version` is 2.7.0 simulation. Apex `/api/labs/live` is 200 with 100 pairs.

### Decisions to Promote
- Promoted: D-QS-051. R3 planning only; QS-03C and QS-04B stay unauthorized.
- Promoted: D-QS-052. R3 owner answers authorize QS-03C and QS-04B.
- Promoted: D-QS-053. v2.3.0 Labs opens on a recorded Coinbase public tape.
- Promoted: D-QS-054. STANDBY Labs opens on a live Coinbase public paper feed.
- Promoted: D-QS-055. v1 paper Coinbase CDP key is a container secret.
- Promoted: D-QS-056. QS-03C customer experience is on STANDBY.
- Promoted: D-QS-057. v2.4.0 Labs opens on a live Coinbase public paper feed.
- Promoted: D-QS-058. v2.5.0 ships QS-03C Labs roles, replay controls, and engine timings.
- Promoted: D-QS-059. STANDBY Labs screens live Coinbase quotes in a discovery paper book.
- Promoted: D-QS-060. v2.6.0 ships the discovery paper book.
- Promoted: D-QS-061. STANDBY Labs scales the live Coinbase paper feed toward 100 USD pairs.
- Promoted: D-QS-062. STANDBY Labs keeps the live paper payload readable and discovery entries precise.
- Promoted: D-QS-063. v2.7.0 ships the 100-pair live feed and discovery accounting fixes.

### Blockers / Risks
- v2.7.0 is LIVE on GREEN CT210. BLUE CT209 is STANDBY on the same release.
- Live paper books pause if Labs and `/api/labs/live` are idle.
- Do not start paid Arena until keys and a spend cap exist.
- Do not start live capital.
- Do not deploy parked v1 onto CT209/CT210.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/labs` (GREEN CT210, v2.7.0 `2ca7e24`)
- STANDBY: `https://blue.quantshift.io/labs?run=live` (BLUE CT209, `2ca7e24`)
- Release: `https://github.com/heybearc/quantshift/releases/tag/v2.7.0`
- Private motion prototype: `/Users/cory/Documents/ChatGPT/Chief Architect/QuantShift-Motion.html`

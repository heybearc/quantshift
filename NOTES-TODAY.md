---
date: 2026-12-26
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- v2.8.0 shipped R2 operating workspace (D-QS-065). LIVE is BLUE CT209. Broker, paper orders, and QS-09 stay off.

### Discoveries / Notes
- 2026-12-26: R2 package SHA256 `9f03e3d4bcaad9cd470030550b05790d38f3f2646fa2ac3296cb8323d0f433bc` confirmed. Local implementation started on `main` `ac8fee1`. Changes stay uncommitted and undeployed.
- 2026-12-26: R2 local kernel and signed-in UI are in the working tree. Pytest 131. Local Next build. Journey walk on `127.0.0.1:3014`. Designer critic ran; qa-01 captures unverified.
- 2026-12-26: Local worker holds the Labs lease. External gates remain off: broker, paper orders, pilot, paid services, customer access, real capital, QS-09.
- 2026-12-26: `/checkpoint` recorded LIVE GREEN CT210 `2ca7e24` v2.7.0 and STANDBY BLUE CT209 `84672de`. Both `/api/version` endpoints report 2.7.0 simulation.
- 2026-12-26: `/ship` and `/sync` released v2.8.0. qa-01 Labs gate 76/76 plus 33 generated tests. Apex `/api/version` is 2.8.0. LIVE BLUE CT209.
- 2026-12-25: `/ship` and `/sync` released v2.7.0. qa-01 Labs gate 68/68 plus 8 generated tests. Apex `/api/labs/live` is 200 with 100 pairs.
- Live BTC generated test waits for the live fill and pair count before asserting the ledger.

### Decisions to Promote
- Promoted: D-QS-065. v2.8.0 ships the R2 operating workspace with gates still off.
- Promoted: D-QS-064. R2 full application and broker paper readiness build is authorized locally.
- Promoted: D-QS-063. v2.7.0 ships the 100-pair live feed and discovery accounting fixes.

### Blockers / Risks
- R2 `GET /api/labs/live` is read-only. The local worker must keep running or Labs shows the last snapshot.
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

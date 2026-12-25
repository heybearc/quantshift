# QuantShift v2 checkpoint

**Updated:** 2026-12-25  
**Branch:** `main`  
**Worktree:** `/Users/cory/Projects/quantshift`  
**Mode:** simulation only  
**LIVE / STANDBY:** LIVE BLUE CT209 is v2.6.0 `e866e74`. STANDBY GREEN CT210 is `d6a3b06` with the 100-pair live feed and payload/discovery fixes.

| ID | Status | Evidence |
|---|---|---|
| QS-00 | Done | Recovery folder, disposition docs |
| QS-01 | Done | Simulator tests covering T02–T08 |
| QS-02 | Done | Journal, replay, independent score |
| QS-03 | Smoke done | Labs terminal. Visual acceptance reopened as QS-03B. |
| QS-03B | Done | Combined Terminal, Journal/Ledger, and Observation. Event 5 ledger: cash $9,497 + holdings $500 = equity $9,997, net −$3. Pytest 85. qa-01 Labs 46/46. Shipped in v2.2.0. |
| QS-03C | Done | Event-linked roles, one-shot motion, speed, keyboard, reduced motion, Engine Performance. Shipped in v2.5.0. qa-01 Labs 58/58. |
| QS-04 | Done | Research loop, T09–T12 and T15 |
| QS-04B | Done | Live and recorded discovery screens shipped in v2.6.0. 100-pair live universe plus payload/discovery fixes on STANDBY. qa-01 Labs 66/66. |
| QS-05 | Done | Six equal-start books, Moonshot T16, scripted Arena |
| QS-06 | Done | Registry, candidate 184 T17, approval binding T18, suspend/rollback T19 |
| QS-07 | Done | Mandate, arbitration T20, dispatch T21, isolation T22, briefing and request 472 T23. Shipped in v2.1.0. |
| QS-08 | Done | Security identities, restore drill T24, reliability, CT209/CT210 targets, retirement rehearsal T25, live-path denial T26. Pytest 82. qa-01 full suite 38/38. Shipped in v2.1.0. |
| QS-09 | Out of current scope | T26 negative live-path proof recorded. Live pilot stays unauthorized. |

## Assumptions

- Screening defaults are research criteria, not capital authority.
- QS-04 uses scripted replies only. No paid model call.
- QS-05 Arena adapters are scripted. No paid provider call. Moonshot stays off the $10,000 rank.
- QS-06 stays simulation-only. Candidate 184 cannot reach shadow, paper, live, or Command while validation is pending.
- QS-07 Command starts in shadow, then paper. Live capital stays 0.00. Labs cannot replace Command policy.
- QS-08 operations stay scripted. Restore drills keep the ledger independent of the web revision. Passing CI cannot authorize capital.

## Next

Live payload and discovery accounting fixes are on STANDBY. Switch LIVE only on explicit `/ship`. LIVE Labs live feed stays 503 until that ship. Stay simulation-only. QS-09 stays out of scope. Do not start live capital.

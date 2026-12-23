# QuantShift v2 checkpoint

**Updated:** 2026-12-23  
**Branch:** `feature/v2-offline`  
**Worktree:** `/Users/cory/Projects/quantshift-v2`  
**Mode:** simulation only  
**LXC / deploy:** not required for QS-00 through QS-04

| ID | Status | Evidence |
|---|---|---|
| QS-00 | Done locally | Recovery folder, worktree, disposition docs |
| QS-01 | Done locally | Simulator tests covering T02–T08 |
| QS-02 | Done locally | Journal, replay, independent score |
| QS-03 | Done locally | Labs terminal at http://127.0.0.1:3012/labs |
| QS-04 | Done locally | Research loop, T09–T12 and T15, Architect/Autonomous pages |
| QS-05 | Not started | |
| QS-06 | Not started | |
| QS-07 | Not started | |
| QS-08 | Not started | |
| QS-09 | Out of current scope | T26 negative live-path proof later |

## Assumptions

- First slices stay local. Port 3001 is occupied by an unrelated process; v2 UI uses 3012.
- Screening defaults are research criteria, not capital authority.
- v1 paper processes may still be running on fleet hosts; this worktree does not touch them.
- QS-04 uses scripted replies only. No paid model call.

## Next

QS-05 experiments: six equal-start comparisons, separate Moonshot, Arena adapter tests, and a fresh prospective pilot. Stay local and simulation-only.

# QuantShift v2 checkpoint

**Updated:** 2026-12-23  
**Branch:** `feature/v2-offline`  
**Worktree:** `/Users/cory/Projects/quantshift-v2`  
**Mode:** simulation only  
**LXC / deploy:** not required for QS-00 through QS-06. `.no-auto-deploy` remains set.

| ID | Status | Evidence |
|---|---|---|
| QS-00 | Done locally | Recovery folder, worktree, disposition docs |
| QS-01 | Done locally | Simulator tests covering T02–T08 |
| QS-02 | Done locally | Journal, replay, independent score |
| QS-03 | Done locally | Labs terminal at http://127.0.0.1:3012/labs |
| QS-04 | Done locally | Research loop, T09–T12 and T15, Architect/Autonomous pages |
| QS-05 | Done locally | Six equal-start books, Moonshot T16, scripted Arena, read-only ingestion, frozen 30-day pilot |
| QS-06 | Done locally | Registry, candidate 184 T17, approval binding T18, suspend/rollback T19 |
| QS-07 | Not started | |
| QS-08 | Not started | |
| QS-09 | Out of current scope | T26 negative live-path proof later |

## Assumptions

- First slices stay local. Port 3001 is occupied by an unrelated process; v2 UI uses 3012.
- Screening defaults are research criteria, not capital authority.
- v1 paper processes may still be running on fleet hosts; this worktree does not touch them.
- QS-04 uses scripted replies only. No paid model call.
- QS-05 Arena adapters are scripted. No paid provider call. Moonshot stays off the $10,000 rank.
- QS-06 stays simulation-only. Candidate 184 cannot reach shadow, paper, live, or Command while validation is pending. Live capital stays out of scope.

## Next

QS-07 Command: portfolio arbitration, mandate controls, agent roster, executive briefing and research feedback loop. Simulated shadow then paper. Stay local and simulation-only.

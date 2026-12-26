# QuantShift R2 route register

Baseline: `main` `ac8fee1`. Revision: local R2 working tree, 26 December 2026.
Demo and shell routes cannot appear as operational. Rendered acceptance remains unverified until qa-01 captures.

| Route | Owning module | Data source | Permission | Action | Empty state | Missing test | Class |
|---|---|---|---|---|---|---|---|
| `/` | OverviewBoard | operating overview | signed-in member | next action | Paper account disconnected | Q02/Q03 rendered | operational |
| `/onboarding` | Onboarding | operating onboard | local owner; customer gate off | create isolated workspace | disclosure required | Q21 | operational gated |
| `/labs` | LabsTerminal | live snapshot + recorded tape | member | inspect run | no saved run / worker snapshot missing | Q03/Q10 | research |
| `/labs/journal` | LabsJournal | labs session | member | trace events | no fills | Q19 | research |
| `/labs/observe` | LabsObservation | labs session | member | monitor | stale/unavailable | Q11 | research |
| `/labs/replay` | LabsTerminal | labs session | member | scrub cursor | no events | back-nav | research |
| `/labs/research` | OperatingLabsBoard | hypotheses/versions | researcher | save/freeze/submit | no saved runs | Q04 | research |
| `/labs/experiments` | OperatingLabsBoard | experiments | researcher | compare held-out | no experiments | Q04/Q05 | research |
| `/labs/compare` | OperatingLabsBoard | experiments | researcher | compare baselines | no experiments | Q05 | research |
| `/labs/costs` | OperatingLabsBoard | version costs | researcher | inspect costs | no versions | Q05 | research |
| `/labs/leaderboard` | OperatingLabsBoard | experiments | researcher | view ranks | no ranks; rank grants no authority | Q05 | research |
| `/labs/arena` | OperatingLabsBoard | arena records | researcher | research only | paid calls off | Q22 | research isolated |
| `/labs/moonshot` | OperatingLabsBoard | isolated research | researcher | inspect | no moonshot records | isolation | research isolated |
| `/labs/agents` | OperatingLabsBoard | worker events | researcher | inspect roles | no attributable events | Q10 | research |
| `/labs/settings` | OperatingLabsBoard | workspace settings | researcher | inspect ceilings | paid services gated | Q22 | research |
| `/labs/portfolios/architect` | OperatingLabsBoard | experiments | researcher | inspect | no portfolio records | Q05 | research |
| `/labs/portfolios/autonomous` | OperatingLabsBoard | experiments | researcher | inspect | no portfolio records | Q05 | research |
| `/labs/candidates` | OperatingGovernanceBoard | versions | member | list | no submitted evidence | Q06 | operational |
| `/labs/candidates/[id]` | OperatingGovernanceBoard | version lookup | member | review | unknown id | Q06/Q07 | operational |
| `/labs/candidates/184` | OperatingGovernanceBoard | dynamic lookup of id 184 | member | review | no authorized 184 record | sample id retired | operational |
| `/labs/validation` | OperatingGovernanceBoard | versions | reviewer | independent review | no evidence | Q06 | operational |
| `/governance` | OperatingGovernanceBoard | versions + review events | member | review | no evidence | Q06 | operational |
| `/strategies/registry` | OperatingGovernanceBoard | versions | member | list | empty registry | Q07 | operational |
| `/strategies/registry/[id]/versions` | OperatingGovernanceBoard | version | member | inspect | unknown id | Q07 | operational |
| `/strategies/registry/[id]/compare` | OperatingGovernanceBoard | version | member | compare | unknown id | Q07 | operational |
| `/strategies/registry/[id]/rollback` | OperatingGovernanceBoard | version | owner | preview | unknown id | Q07 | operational |
| `/strategies/registry/184/*` | OperatingGovernanceBoard | lookup 184 | member | inspect | no 184 record | sample id retired | operational |
| `/promotions` | OperatingGovernanceBoard | versions | member | list | no promotions | Q07 | operational |
| `/promotions/[id]` | OperatingGovernanceBoard | version | owner | grant later | unknown id | Q07 | operational |
| `/promotions/184` | OperatingGovernanceBoard | lookup 184 | owner | inspect | no 184 record | sample id retired | operational |
| `/command` | OperatingCommandBoard | paper adapter + mandates | member | inspect holds | Paper account disconnected | Q12 | operational gated |
| `/command/portfolio` | OperatingCommandBoard | paper readback | member | inspect | disconnected, no cash | Q12 | operational gated |
| `/command/agents` | OperatingCommandBoard | worker/lease | member | inspect | no fake workers | Q10 | operational |
| `/command/strategies` | OperatingCommandBoard | approved versions | member | inspect | none eligible | Q07 | operational |
| `/command/decisions` | OperatingCommandBoard | intents | operator | inspect holds | no intents | Q13 | operational gated |
| `/command/mandates` | OperatingCommandBoard | mandates | owner | inspect | no mandate | Q13 | operational |
| `/command/approvals` | OperatingCommandBoard | version hashes | owner | inspect | no approval | Q07 | operational |
| `/command/interventions` | OperatingCommandBoard | gates | operator | pause/stop later | gates off | Q13 | operational gated |
| `/command/briefings` | OperatingCommandBoard | journal feedback | member | inspect | no briefing | Q19 | operational |
| `/journal` | OperatingJournalBoard | journal + events | member | trace | no broker entries | Q16/Q19 | operational |
| `/ops` | OperatingOpsBoard | lease, paper, events | operator/owner | inspect | missing heartbeat | Q11/Q17 | operational |
| `/ops/security` | OperatingOpsBoard | gates + membership | operator | inspect | customer access gated | Q08 | operational |
| `/ops/restore` | OperatingOpsBoard | backup/rebuild | operator | inspect | no restore drill yet | Q20 | operational |
| `/ops/reliability` | OperatingOpsBoard | worker fence | operator | inspect | no lease | Q10/Q17 | operational |
| `/ops/rollout` | OperatingOpsBoard | local color only | operator | inspect | deploy gated | Q17 | operational gated |
| `/ops/retirement` | OperatingOpsBoard | parked v1 note | operator | inspect | v1 stays parked | Q22 | operational |

Named gaps: qa-01 six-width captures, broker paper readback, paper order lifecycle, 24-hour unattended pilot, customer access, and paid Arena remain pending separate approval.

# QuantShift Plan

**Last updated:** 2026-12-27  
**Current phase:** R3.1 read-only paper candidate on STANDBY only. v2.9.0 remains LIVE. External activation gated.
**Status:** Pre-production. v2.9.0 Terminal shipped (D-QS-066). R3.1 STANDBY authorized (D-QS-067). External activation gated. No live capital.

This plan is the QuantShift v2 rebuild handoff. It supersedes the v1 production roadmap, the old paper-window gate, and every earlier planned item that assumed v1 continuity. The archived v1 roadmap is `docs/archive/PLAN-v1-production-roadmap-2026-12-24.md`. Full handoff text lives in `v2/docs/handoff/`.

**LIVE:** GREEN CT210, v2.9.0 `b086826`. **STANDBY:** BLUE CT209, R3.1 candidate `7b9d55e` pending hosted QA close. `/ship` and `/sync` release v2 Labs from `main` (D-QS-046). Parked v1 stays recoverable. Do not start live capital. Do not start CT101. Do not deploy parked v1 onto CT209/CT210.

---

## Authority

Owner decision, applied last (D-QS-038): QuantShift is pre-production. Rebuild around human-governed autonomous portfolio management. Preserve good pieces where they earn their place. Replace or archive the rest. Reproducing v1 screens, maintaining legacy interfaces, and finishing the old paper validation window are not requirements.

The product has three divisions:

| Division | Owns | Boundary |
|---|---|---|
| Labs | Discovery, experimentation, Arena, Moonshot, failure analysis | Propose and revise simulated policies. No broker or deployment capability. |
| Governance | Registry, independent validation, approvals, mandates, audit | A research actor cannot validate or approve its own work. |
| Command | Operating portfolio, arbitration, risk, interventions, briefings | Shadow, then paper. Live capital stays a separate later decision. |

Cory grants, limits, and revokes authority. AI manages eligible strategies inside those mandates and can sit entirely in cash. Eligibility is distinct from activation. Ranking cannot confer authority.

Success: one decision can be followed from observation through hypothesis, replay, forward test, governance, allocation, risk approval or denial, simulated execution, net ledger, and next-day learning. Every headline figure drills into events. The same path works for a loss, a timeout, an empty market, or a suspended strategy.

Handoff package: `v2/docs/handoff/00-START-HERE.md` through `06-CURSOR-PROMPTS.md`, plus `references/QuantShift-AI-Research-Plan.md`. Private visual references stay outside the published web bundle.

---

## Current Phase

### Active Work

**Current focus:** R3.1 read-only paper candidate is on `main` `7b9d55e` and STANDBY BLUE. See v2/docs/R3-PAPER-READ.md. Hosted QA, session issuance, and independent ledger projection remain pending. Broker connection, paper orders, 24-hour pilot, customer beta, and QS-09 stay gated.

- [x] Stage 0 route register, lint/cursor, back navigation
- [x] Stage 1A tenant event store, worker, Labs/Governance records
- [x] Stage 1B paper-only adapter and disconnected Command UI (gates off)
- [x] Stage 2 mandate binding, risk, reconciliation (paper orders gated)
- [ ] Stage 3 unattended-pilot activation and 24-hour evidence (engineering present, activation gated)
- [ ] Stage 4 customer beta, qa-01 visual acceptance, broker paper proof (engineering present, activation gated)

- [x] Security boundaries: separate runtime identities, fail-closed mandates, no live order path (T22, T26 negative proof)
- [x] Restore drills: replay after restart, snapshot restore, ledger rebuild from events (T06, T24)
- [x] Reliability: one writer per book, stale data as unknown, independent stop paths (T19, T21, T24)
- [x] Rollout evidence: confirm CT209/CT210 as the v2 targets before any further authorized deploy (T01)
- [x] Retirement evidence: v1 backups restorable, no simultaneous writers, shared services kept (T25)
- [x] QS-08 Operations on STANDBY. Switch LIVE only on explicit `/release`. LIVE stays v2.0.0.
- [x] `/ship` and `/sync` released v2.1.0. LIVE GREEN CT210. STANDBY BLUE CT209.
- [x] **QS-03B Labs terminal restoration** — Combined A Terminal, B Journal/Ledger, C Observation. Event 5 ledger reconciled. Shipped in v2.2.0.
- [x] `/ship` and `/sync` released v2.2.0. LIVE BLUE CT209. STANDBY GREEN CT210.
- [x] **R3 planning** — Read-only gap assessment for QS-03C and QS-04B. Hold remains. No implementation.
- [x] **R3 owner answers** — Both QS-03C and QS-04B authorized. D-QS-052.
- [x] **Recorded Coinbase paper books** — Offline public tape, cash book, BTC hold. Shipped in v2.3.0.
- [x] `/ship` and `/sync` released v2.3.0. LIVE GREEN CT210. STANDBY BLUE CT209.
- [x] **Live Coinbase public paper feed** — Shipped in v2.4.0. LIVE BLUE CT209. STANDBY GREEN CT210.
- [x] `/ship` and `/sync` released v2.4.0. LIVE BLUE CT209. STANDBY GREEN CT210.
- [x] **QS-03C customer experience** — Shipped in v2.5.0. LIVE GREEN CT210. STANDBY BLUE CT209.
- [x] `/ship` and `/sync` released v2.5.0. LIVE GREEN CT210. STANDBY BLUE CT209.
- [x] **QS-04B discovery screen** — Deterministic live and recorded discovery books. Shipped in v2.6.0. LIVE BLUE CT209. STANDBY GREEN CT210.
- [x] `/ship` and `/sync` released v2.6.0. LIVE BLUE CT209. STANDBY GREEN CT210.
- [x] **QS-04B scale toward 100** — Live Coinbase public feed polls up to 100 liquid USD pairs. Shipped in v2.7.0.
- [x] **QS-04B live payload and discovery accounting** — Live API buffer, decision trim, pending-buy hold, and sub-cent entries. Shipped in v2.7.0.
- [x] `/ship` and `/sync` released v2.7.0. LIVE GREEN CT210. STANDBY BLUE CT209.
- [x] **R2 operating workspace** — Overview, Journal, Onboarding, gated Command Paper, snapshot-only live Labs. Shipped in v2.8.0.
- [x] `/ship` and `/sync` released v2.8.0. LIVE BLUE CT209. STANDBY GREEN CT210.
- [x] `/ship` and `/sync` released v2.9.0 Labs Terminal and live-feed recovery. LIVE GREEN CT210 `b086826`. STANDBY BLUE CT209.
- [ ] **R3.1 read-only paper snapshots** — Candidate `7b9d55e` on STANDBY only. Hosted QA pending. No activation.

### Completed This Phase

- ✅ QS-00 inventory, archive, and design (2026-12-23)
- ✅ QS-01 independent simulator, T02–T08 (2026-12-23)
- ✅ QS-02 evidence and evaluator, T06–T12 (2026-12-23)
- ✅ QS-03 Labs vertical UI slice, T13–T14 (2026-12-23)
- ✅ QS-04 research loop, T09–T12 and T15 (2026-12-23)
- ✅ QS-05 experiments: six equal-start books, Moonshot, scripted Arena (2026-12-24)
- ✅ QS-06 governance: registry, candidate 184, validation, approval, rollback (2026-12-24)
- ✅ v2.0.0 `/ship` and `/sync`. LIVE BLUE CT209. STANDBY GREEN CT210. (2026-12-24)
- ✅ QS-07 Command on STANDBY GREEN CT210: mandate, arbitration, interventions, briefing, request 472 (2026-12-24)
- ✅ QS-08 Operations on STANDBY GREEN CT210: security, restore, reliability, rollout, retirement (2026-12-24)
- ✅ v2.1.0 `/ship` and `/sync`. LIVE GREEN CT210. STANDBY BLUE CT209. (2026-12-24)
- ✅ QS-03B Labs restoration: marked ledger, Terminal, Journal, Observation (2026-12-24)
- ✅ v2.2.0 `/ship` and `/sync`. LIVE BLUE CT209. STANDBY GREEN CT210. (2026-12-24)
- ✅ Recorded Coinbase paper books in Labs (2026-12-25)
- ✅ v2.3.0 `/ship` and `/sync`. LIVE GREEN CT210. STANDBY BLUE CT209. (2026-12-25)
- ✅ Live Coinbase public paper feed on STANDBY BLUE CT209 `83b46db` (2026-12-25)
- ✅ v2.4.0 `/ship` and `/sync`. LIVE BLUE CT209. STANDBY GREEN CT210. (2026-12-25)
- ✅ QS-03C on STANDBY GREEN CT210 `d308bdb`. (2026-12-25)
- ✅ v2.5.0 `/ship` and `/sync`. LIVE GREEN CT210. STANDBY BLUE CT209. (2026-12-25)
- ✅ QS-04B discovery paper book on STANDBY BLUE CT209 `72868e5`. (2026-12-25)
- ✅ v2.6.0 `/ship` and `/sync`. LIVE BLUE CT209. STANDBY GREEN CT210. (2026-12-25)
- ✅ QS-04B 100-pair live feed on STANDBY GREEN CT210 `d040a66`. (2026-12-25)
- ✅ QS-04B live payload and discovery accounting on STANDBY GREEN CT210 `d6a3b06`. (2026-12-25)
- ✅ v2.7.0 `/ship` and `/sync`. LIVE GREEN CT210. STANDBY BLUE CT209. (2026-12-25)

---

## Delivery sequence

Each item is a deliverable. Validation cannot be toggled off. Status lives here and in `v2/docs/CHECKPOINT.md`.

| ID | Milestone | Acceptance | Tests | Status |
|---|---|---|---|---|
| QS-00 | Inventory, archive and design | Recovery map, v1 disposition, v2 boundary | T01 | Done |
| QS-01 | Independent simulator | Synthetic book with costs, causal quotes, holds, one net balance | T02–T08 | Done |
| QS-02 | Evidence and evaluator | Journal, replay, marked curves, independent scores | T06–T12 | Done |
| QS-03 | Vertical UI slice | Labs terminal from fixture events, rejected order, replay | T13–T14 | Smoke done; visual acceptance reopened as QS-03B |
| QS-03B | Terminal experience restoration | Combined A/B/C Labs, ledger at every cursor, T13–T14 | T13–T14 | Done; shipped in v2.2.0 |
| QS-03C | Customer experience motion and Engine panel | Event-linked roles, one-shot motion, T14 viewports, labeled timings | T13–T14 | Built; STANDBY visual sign-off pending |
| QS-04 | Research loop | Charter, tools, genealogy, frozen vs adaptive, research memory | T09–T12, T15 | Done |
| QS-04B | Autonomous discovery and forward simulation | Offline recorded-data first; separately gated read-only feed; no broker | T09–T16 | Recorded tape v2.3.0; live feed v2.4.0; discovery v2.6.0; 100-pair live universe and payload/discovery fixes v2.7.0 |
| QS-05 | Experiments | Six equal-start books, Moonshot, Arena, frozen 30-day pilot | T10–T16 | Done |
| QS-06 | Governance | Registry, candidate 184, validation, scoped approval, rollback | T17–T19 | Done |
| QS-07 | Command | Arbitration, mandates, roster, briefing, research loop. Shadow then paper. | T18–T23 | Done |
| QS-08 | Operational readiness | Security, restore drills, reliability, rollout and retirement evidence | T01, T19–T25 | Done |
| QS-09 | Optional future live pilot | Separate owner decision, limited rollout, independent halt | T26 | Out of current scope |

QS-04, QS-05, QS-06, and QS-07 stay scripted. No paid model call. No paid provider call. Screening defaults are research criteria, not capital authority.

---

## Prioritized Backlog

### High Priority

- [x] **QS-08 operational readiness** — Security boundaries, restore drills, reliability, rollout and retirement evidence. Tests T01 and T19–T25.
- [x] **Ship QS-08 with Command as v2.1.0** — LIVE GREEN CT210. STANDBY BLUE CT209. Operations stay simulation-only. Candidate 184 stays blocked. Live capital stays 0.00.
- [x] **QS-03B Labs restoration** — Combined Terminal, Journal/Ledger, and Observation. Event 5: cash $9,497 + holdings $500 = equity $9,997, net −$3. Shipped in v2.2.0.
- [x] **R3 planning** — Gap assessment for QS-03C and QS-04B. Hold remains until Cory authorizes each next action.
- [x] **R3 owner answers** — Both scopes authorized. D-QS-052.
- [x] **Recorded Coinbase paper books** — Offline public tape in Labs. Shipped in v2.3.0. Not a live feed.
- [x] **QS-03C customer experience** — Event-linked roles, one-shot motion, speed, keyboard, reduced motion, Engine Performance panel. On STANDBY GREEN CT210 `d308bdb`. Visual sign-off pending.
- [x] **QS-04B live public feed** — Recorded tape shipped in v2.3.0. Live Coinbase public feed shipped in v2.4.0. No broker.
- [x] **QS-04B discovery screen** — Deterministic live and recorded discovery books. Shipped in v2.6.0. LIVE BLUE CT209. STANDBY GREEN CT210.
- [x] **QS-04B scale toward 100** — Live feed polls up to 100 liquid USD pairs after container timings. On STANDBY. Switch LIVE only on explicit `/ship`.
- [x] **QS-04B live payload and discovery accounting** — Live API stays readable as books grow. Discovery holds pending buys and keeps sub-cent entries. On STANDBY. Switch LIVE only on explicit `/ship`.
- [ ] **Keep v1 recoverable** — `archive/v1`, tag `v1-final`, powered-off CT100/101/137/138, and `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`. Level C deletion waits for a later decision.

### Medium Priority

- [x] **T26 negative live-path proof** — Offline test that no enabled live path exists in the present scope. Does not authorize capital.
- [ ] **Level C offboarding of parked v1** — After v2 is confirmed. Do not GitHub-archive `heybearc/quantshift`. Do not run the Level B archive script.

### Low Priority

- [ ] **QS-09 live pilot** — Separate decision record, terms review, authorized limited rollout, independent halt. Outside current execution scope.
- [ ] **Later venue tracks** — Alpaca equity, Kraken, sprint cohort, optional Solana DEX read-only research. Score each venue on its own. No private wallet keys in Labs.

---

## Acceptance tests

Full text: `v2/docs/handoff/05-ACCEPTANCE.md`. Fixtures: `v2/docs/handoff/04-EXAMPLES.json`.

| ID | Scenario | Milestone |
|---|---|---|
| T01 | Dirty source inventory and restore | QS-00, QS-08 |
| T02–T08 | Causal fills, costs, holds, recovery, marked drawdown | QS-01, QS-02 |
| T09–T12 | Time travel, Architect vs Autonomous, Arena costs, robustness | QS-02, QS-04, QS-05 |
| T13–T14 | Replay integrity and rendered Labs pages | QS-03, QS-03B |
| T15 | Research interface denies secrets and rule changes | QS-04 |
| T16 | Moonshot keeps every session | QS-05 |
| T17–T19 | Candidate 184 blocked, approval binding, suspend/rollback | QS-06, QS-08 |
| T20–T23 | Arbitration, mandate dispatch, isolation, briefing and request 472 | QS-07, QS-08 |
| T24–T25 | Rollback/restore while simulation runs; legacy retirement rehearsal | QS-08 |
| T26 | Future pilot readiness; present scope has no live path | QS-09 / QS-08 proof |

---

## Known Issues

- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- v2.7.0 is LIVE on GREEN CT210 `2ca7e24`. STANDBY is BLUE CT209 `84672de`. LIVE `/api/labs/live` returns 200 with 100 pairs.
- Live paper books advance on Labs or `/api/labs/live` requests. They pause if nothing is polling.
- Recorded Coinbase tape remains available as offline replay.
- v1 containers are powered off, not deleted.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- QuantShift `.cloudy-work` pin is still behind Cloudy-Work `1b104ac`.

---

## Roadmap

### QS-00 through QS-07
**Status:** QS-00–QS-06 shipped in v2.0.0. QS-07 Command and QS-08 Operations shipped in v2.1.0.  
**Objectives:** Clean v2 Labs, Governance, and Command. Simulation only.

### QS-08 operational readiness
**Status:** Shipped in v2.1.0. LIVE GREEN CT210. STANDBY BLUE CT209.  
**Objectives:**
- Security boundaries and fail-closed authority
- Restore drills and replay after restart
- Reliability, rollout evidence, and v1 retirement evidence

**Deliverables:**
- T01, T19–T25 evidence
- Confirmed v2 deploy targets
- No live capital

### QS-09 optional future live pilot
**Status:** Out of current scope  
**Objectives:** Separate owner decision before any real-money path.

---

## Constraints

- Simulation only. Live capital stays 0.00.
- Do not start CT101. Do not deploy parked v1 onto CT209/CT210.
- Do not import v1 P&L as v2 balances. Do not put Labs closes into the old house sample.
- Labs cannot replace Command policy. Candidate 184 stays blocked while validation is pending.
- Switch LIVE only on explicit `/release`.
- Keep private design references, machine snapshots, and secrets out of the published web bundle.

---

## Notes

- Checkpoint: `v2/docs/CHECKPOINT.md`
- Disposition: `v2/docs/DISPOSITION.md`
- Recovery: `v2/docs/RECOVERY.md`
- Decisions: D-QS-038 through D-QS-057
- First useful demo from the handoff remains the five-unit accounting fixture: $5 gross becomes a $1.03 Coinbase loss, and Command cannot allocate to an unvalidated candidate.

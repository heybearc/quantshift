# QuantShift Task State

**Last updated:** 2026-12-27
**Candidate branch:** `main` `7b9d55e`
**Working on:** R3.1 read-only paper candidate. STANDBY only. External gates off.

---

## Current Task
R3.1 `7b9d55e` is on `main`. LIVE GREEN CT210 remains v2.9.0 `b086826`. STANDBY BLUE CT209 checkout is `7b9d55e`; last MCP deploy was still running at checkpoint. Hosted qa-01 Labs and operating regressions are not recorded in this chat. Broker connect, paper orders, unattended pilot, paid services, customer access, real capital, and QS-09 stay off.

### What I'm doing right now
Checkpoint close only. Context budget is hard. Resume in a new chat: verify STANDBY health, isolated data, rollback target `b086826`, then finish hosted QA. No `/ship`, `/sync`, or traffic change.

### Recent completions
- ✅ 2026-12-26: `/ship` and `/sync` released v2.9.0. qa-01 Labs gate 88/88 plus 5 generated tests. LIVE GREEN CT210 `b086826`.
- ✅ 2026-12-26: Live discovery reject-flood fix so `/api/labs/live` returns 200.
- ✅ 2026-12-26: `/ship` and `/sync` released v2.8.0. R2 operating records, gated Command Paper.

### Next steps
1. Open a new chat and run `/checkpoint`.
2. Finish R3.1 STANDBY verification and qa-01 Labs/operating regressions. Keep all gates off.
3. Do not count offline tests as broker proof.
4. Keep v1 recoverable. Do not deploy parked v1 onto CT209/CT210.

## Known Issues
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Private motion prototype stays outside the repo.
- Q02, Q12, Q14, Q17, Q18, Q19 remain pending external approval or qa-01.
- Compare/Costs/Leaderboard/Ops subroutes still share boards and need later expansion.
- `.cloudy-work` remains dirty and uncommitted.
- R3.1 session issuance and independent ledger projection are pending. No activation.
- Context budget hard at checkpoint: open a new chat before more feature work.

## Exact Next Command
```bash
# New chat. Gates stay off. Do not connect a broker or start paper orders.
# /checkpoint
curl -sS https://quantshift.io/api/version
curl -sS http://10.92.3.104:3001/api/version
```

## Rollback
R3.1 STANDBY rollback target is v2.9.0 `b086826` on BLUE CT209. LIVE GREEN CT210 stays `b086826` until a separately authorized `/ship`. Parked v1 stays untouched.

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

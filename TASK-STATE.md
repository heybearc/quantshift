# QuantShift Task State

**Last updated:** 2026-12-18
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — expectancy window open since 2026-12-18

---

## Current Task
**Phase 1.5.9 paper validation.** The 2026-12-15 window is closed. The new clock is 2026-12-18 through about 2027-01-15. Gate: at least 10 closes across equity, Coinbase, and Kraken from washout, volatility break, and Kraken band snap; expectancy after estimated costs positive; profit factor at least 1.3; drawdown under 15%. Win rate is diagnostic. Do not start live capital. Do not start CT101.

### What I'm doing right now
v1.23.0 (`34596a5`) is on STANDBY green. Trading gate 51/51 passed. CT100 is on `34596a5` with all four books active. LIVE is still blue on v1.22.2 until `/release`. CT101 stays stopped. No live capital.

### Recent completions
- ✅ 2026-12-18: paper window restarted on expectancy after costs. Win-rate gate retired.
- ✅ 2026-12-18: v1.23.0 deployed to STANDBY green. Evaluation page live. Bots restarted on CT100.

### Next steps
1. Keep the 2026-12-18 window running. Count only closes from washout, volatility break, and Kraken band snap.
2. Score the window on Evaluation. Do not start live capital.
3. `/release` only when asked, to put v1.23.0 on LIVE.

## Known Issues
- CT101 is not a spare that can take the books.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- `journalctl` on CT100 hung during the post-restart check. Heartbeats and regime rows were fresh without it.
- LIVE is still blue on v1.22.2. Evaluation is on STANDBY green until `/release`.

## Exact Next Command
```bash
# Keep the 2026-12-18 paper window. Score expectancy after costs. Do not start live capital.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

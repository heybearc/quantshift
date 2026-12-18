# QuantShift Task State

**Last updated:** 2026-12-18
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — expectancy window open since 2026-12-18

---

## Current Task
**Phase 1.5.9 paper validation.** The 2026-12-15 window is closed. The new clock is 2026-12-18 through about 2027-01-15. Gate: at least 10 closes across equity, Coinbase, and Kraken from washout, volatility break, and Kraken band snap; expectancy after estimated costs positive; profit factor at least 1.3; drawdown under 15%. Win rate is diagnostic. Do not start live capital. Do not start CT101.

### What I'm doing right now
Honest evaluation is in the product. LIVE stays on the previous color until `/release`. CT101 stays stopped. No live capital.

### Recent completions
- ✅ 2026-12-18: paper window restarted on expectancy after costs. Win-rate gate retired.

### Next steps
1. Keep the 2026-12-18 window running. Count only closes from washout, volatility break, and Kraken band snap.
2. Score the window on Evaluation. Do not start live capital.

## Known Issues
- CT101 is not a spare that can take the books.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.

## Exact Next Command
```bash
# Keep the 2026-12-18 paper window. Score expectancy after costs. Do not start live capital.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

# QuantShift Task State

**Last updated:** 2026-12-20
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — expectancy window open since 2026-12-18

---

## Current Task
**Phase 1.5.9 paper validation.** The 2026-12-15 window is closed. The new clock is 2026-12-18 through about 2027-01-15. Gate: at least 10 closes across equity, Coinbase, and Kraken from washout, volatility break, and Kraken band snap; expectancy after estimated costs positive; profit factor at least 1.3; drawdown under 15%. Win rate is diagnostic. The AI house book trades paper beside the rule books and does not count toward that gate. Do not start live capital. Do not start CT101.

### What I'm doing right now
LIVE is blue on `14cbd9c` (v1.24.0). STANDBY is green on `ab4183a` with the next-pass AI rails, closed-market equity decision, and quiet-hour diagnostics. CT100 is on `ab4183a`. CT101 stays stopped. No live capital.

### Recent completions
- ✅ 2026-12-20: v1.24.0 shipped to LIVE blue and synced to green. Trading gate 52/52.
- ✅ 2026-12-20: AI crypto now holds at least an hour and opens at most two names a bar. Equity AI judged Friday's bar after the close (`ab4183a` on STANDBY green). Quiet hour now names washout and band-snap silence. CT100 logrotate is installed; leftover logs compressed from 3.7G to 241M.

### Next steps
1. Keep the 2026-12-18 window running. Count only house closes from washout, volatility break, and Kraken band snap.
2. Watch whether the slower AI crypto books stop paying 40–60 bp on 15-minute churn. Do not add AI closes to the house gate.
3. `/release` only when asked, to put `ab4183a` on LIVE.

## Known Issues
- CT101 is not a spare that can take the books.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- `journalctl` on CT100 hung during the post-restart check. Heartbeats and regime rows were fresh without it.
- House setups are still quiet: Coinbase 15/15 names had no squeeze, no washout, and no band snap on the latest hour.
- Playwright against STANDBY HTTP failed because login cookies are `Secure`. HTTPS `https://green.quantshift.io` passed.
- LIVE is blue on v1.24.0. The next-pass bot and dashboard changes sit on STANDBY green until `/release`.

## Exact Next Command
```bash
# Keep the 2026-12-18 paper window. Score house expectancy after costs. Watch the slower AI books on STANDBY. Do not start live capital.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

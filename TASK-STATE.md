# QuantShift Task State

**Last updated:** 2026-12-20
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — expectancy window open since 2026-12-18

---

## Current Task
**Phase 1.5.9 paper validation.** The 2026-12-15 window is closed. The new clock is 2026-12-18 through about 2027-01-15. Gate: at least 10 closes across equity, Coinbase, and Kraken from washout, volatility break, and Kraken band snap; expectancy after estimated costs positive; profit factor at least 1.3; drawdown under 15%. Win rate is diagnostic. The AI house book trades paper beside the rule books and does not count toward that gate. Do not start live capital. Do not start CT101.

### What I'm doing right now
LIVE is green on `622d819` (v1.23.0). STANDBY is blue on `ca4c2a9` with the AI house book. CT100 is on `ca4c2a9` with all four books active. CT101 stays stopped. No live capital.

### Recent completions
- ✅ 2026-12-18: paper window restarted on expectancy after costs. Win-rate gate retired.
- ✅ 2026-12-18: v1.23.0 deployed. Evaluation page live.
- ✅ 2026-12-19: AI house book recorded as peer paper books (`ca4c2a9`) on STANDBY blue. CT100 restarted onto that commit. Coinbase, Kraken, and sprint AI books opened paper positions. Equity AI waits for a finished daily bar.

### Next steps
1. Keep the 2026-12-18 window running. Count only house closes from washout, volatility break, and Kraken band snap.
2. Watch the AI house book on STANDBY. Do not add AI closes to the house gate. Do not start live capital.
3. `/release` only when asked, to put the AI house book on LIVE.

## Known Issues
- CT101 is not a spare that can take the books.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- `journalctl` on CT100 hung during the post-restart check. Heartbeats and regime rows were fresh without it.
- Crypto and equity bot logs grew to 2.9G and 1.5G and stalled those processes in I/O wait. The live logs were truncated; keep them from growing that large again.
- Playwright against STANDBY HTTP failed because login cookies are `Secure`. Direct API and cookie-injected UI checks passed.
- LIVE is green on `622d819`. The AI house book is on STANDBY blue until `/release`.

## Exact Next Command
```bash
# Keep the 2026-12-18 paper window. Score house expectancy after costs. Watch the AI house book on STANDBY. Do not start live capital.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

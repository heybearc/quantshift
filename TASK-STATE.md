# QuantShift Task State

**Last updated:** 2026-12-18
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — window open since 2026-12-15

---

## Current Task
**Phase 1.5.9 paper validation.** The 2026-11-06 window failed (42.5% win rate, drawdown fine). New clock is 2026-12-15 through about 2027-01-12. Gate unchanged: at least 10 closes across equity, Coinbase, and Kraken from washout, volatility break, and Kraken band snap; win rate at least 45%; drawdown under 20%. Do not loosen those gates. Do not start live capital. Do not start CT101.

The five equity longs (NVDA, MSFT, DIA, SPY, IWM) were sold on 2026-12-14 after the opening orders expired. The journal rows are closed. Those closes are the reset and do not count toward the new window.

`ca60923` asks the shadow book through the Cursor plan (`composer-2.5`, no tools) and adds the daily trend (5, 20, and 60 day move, plus range position) beside the decision bar. Equity still decides once a day, two new names max. Crypto still decides on the finished 15-minute bar. The shadow book never sends a broker order.

### What I'm doing right now
The 2026-12-15 window is open. As of 2026-12-17 at 3:33pm ET the house books had no open trade and no trade touched since Dec 15. The gate is 0 closes toward 10. Shadow crypto books were down $229 on $20,000. Equity's shadow book had sold TTWO and was still long META, GE, and AVGO. v1.22.2 is LIVE on blue. Green is STANDBY on the same version. CT100 is on `c5cc9ba`. CT101 stays stopped. No live capital.

### Recent completions
- ✅ 2026-12-17: paper window still had no house trade. Shadow crypto books were down about 1.1%. Kraken's shadow book had traded 287 of 324 bars and was down $107.
- ✅ 2026-12-14: shipped v1.22.2 (`2e9540d`). Full suite 119/119 and the Close test passed on blue. Traffic switched to blue.
- ✅ 2026-12-14: shipped v1.22.1 (`20eb244`). Trading gate 49/49 plus the regime-confidence test passed on green. Traffic switched to green. Blue synced to `20eb244`.
- ✅ 2026-12-14: the five equity opening sells had expired unfilled. Sold at the market and closed the journal rows: NVDA −$433.12, MSFT −$611.90, DIA −$190.38, SPY −$118.43, IWM −$75.23.
- ✅ 2026-12-14: My book Close sells only the held size while the session is open (`c5cc9ba`, D-QS-034). Deployed to STANDBY blue. Equity bot restarted on CT100.
- ✅ 2026-12-14: shadow book is journaling `composer-2.5` on Kraken, sprint, and Coinbase. Regime label lookup fixed in `01f8c25`.
- ✅ 2026-12-13: shipped v1.22.0. Trading gate 48/48 and the shadow-book release test passed on blue. Traffic switched to blue. Green synced to `3cf388f`.
- ✅ 2026-12-13: shadow book calls Cursor (`composer-2.5`, tools off) and carries the daily trend. Commit `ca60923`. Eight shadow tests passed.
- ✅ 2026-12-12: shadow ledger shipped (`2a01166`) and pulled on CT100. Sprint journaled a hold because no model key was set. Coinbase and Kraken main wrote no shadow row after that restart.
- ✅ 2026-12-12: window scored and failed. OPG sells queued. Kraken ghost OPEN rows voided. Sprint cannot re-enter the same 15-minute bar after a stop. Clock moved to 2026-12-15 (`4bf9eab`).

### Next steps
1. Keep the 2026-12-15 window running. Count only closes from washout, volatility break, and Kraken band snap. Do not count the five Monday closes.
2. Do not retune the shadow book from the Dec 17 sample. Kraken's shadow pace is the thing to watch.

## Known Issues
- LIVE is blue on v1.22.2. Green is STANDBY on the same version. As of 2026-12-17 the new window had no house trade.
- A quiet hour still produces no order until the hour is finished, the bar is in a squeeze, and price breaks a pivot. That gate stays as it is for this window.
- Equity and Coinbase load FinBERT before the first heartbeat. Their CT100 watchdog is 10 minutes. A start that never reaches the loop can still be killed.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- CT101 is not a spare that can take the books. Code is `ab7c61e`, the sprint unit is missing, Redis is a read-only replica, and the bot units are disabled. The monitor only logs.
- prox1 is on Proxmox 9.3.1 and kernel `7.0.14-30-pve`. The NVIDIA driver is not loaded, so Jellyfin stays stopped and Plex has no GPU.
- `ssh` to prox2 (`10.92.0.6`) has no route from this Mac. `qs-primary` answered on 2026-12-14.

## Exact Next Command
```bash
# Keep the 2026-12-15 paper window. Count only washout, volatility break, and Kraken band snap closes. Do not count the five Monday closes.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

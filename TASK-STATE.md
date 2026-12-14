# QuantShift Task State

**Last updated:** 2026-12-14
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — shadow book on the Cursor plan, new clock 2026-12-15

---

## Current Task
**Phase 1.5.9 paper validation.** The 2026-11-06 window failed (42.5% win rate, drawdown fine). New clock is 2026-12-15 through about 2027-01-12. Gate unchanged: at least 10 closes across equity, Coinbase, and Kraken from washout, volatility break, and Kraken band snap; win rate at least 45%; drawdown under 20%. Do not loosen those gates. Do not start live capital. Do not start CT101.

The five equity longs (NVDA, MSFT, DIA, SPY, IWM) have Monday 2026-12-14 OPG sells. Those closes are the reset and do not count toward the new window.

`ca60923` asks the shadow book through the Cursor plan (`composer-2.5`, no tools) and adds the daily trend (5, 20, and 60 day move, plus range position) beside the decision bar. Equity still decides once a day, two new names max. Crypto still decides on the finished 15-minute bar. The shadow book never sends a broker order.

### What I'm doing right now
CT100 is on `126c5d5`. The key is in root-only `/etc/quantshift/shadow.env`, and `cursor-sdk==1.6.0` is installed. Kraken main, Kraken sprint, and Coinbase each have a `composer-2.5` shadow row. Equity and Coinbase use a 10-minute watchdog so FinBERT can finish loading. LIVE is still blue. Green has the regime fix from standby deploys only. The next dashboard release is `/ship`, then `/sync`.

### Recent completions
- ✅ 2026-12-14: shadow book is journaling `composer-2.5` on Kraken, sprint, and Coinbase. Regime label lookup fixed in `01f8c25`. Governance submodule moved to `7bd0a25` (`0a57e3c`). That commit was not deployed.
- ✅ 2026-12-13: shipped v1.22.0. Trading gate 48/48 and the shadow-book release test passed on blue. Traffic switched to blue. Green synced to `3cf388f`.
- ✅ 2026-12-13: shadow book calls Cursor (`composer-2.5`, tools off) and carries the daily trend. Commit `ca60923`. Eight shadow tests passed.
- ✅ 2026-12-12: shadow ledger shipped (`2a01166`) and pulled on CT100. Sprint journaled a hold because no model key was set. Coinbase and Kraken main wrote no shadow row after that restart.
- ✅ 2026-12-12: window scored and failed. OPG sells queued. Kraken ghost OPEN rows voided. Sprint cannot re-enter the same 15-minute bar after a stop. Clock moved to 2026-12-15 (`4bf9eab`).

### Next steps
1. Monday open: confirm the five OPG sells filled and the five equity OPEN rows closed. They are outside the scored window. Equity will not journal until a daily bar is finished.

## Known Issues
- LIVE is blue on v1.22.0. Green standby has `126c5d5` from standby deploys, not from `/ship`. Do not deploy the other node until `/ship` switches traffic and `/sync` deploys the new standby. `0a57e3c` (governance submodule only) is on `main` and not on STANDBY.
- A quiet hour still produces no order until the hour is finished, the bar is in a squeeze, and price breaks a pivot. That gate stays as it is for this window.
- Equity and Coinbase load FinBERT before the first heartbeat. Their CT100 watchdog is 10 minutes. A start that never reaches the loop can still be killed.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- CT101 is not a spare that can take the books. Code is `ab7c61e`, the sprint unit is missing, Redis is a read-only replica, and the bot units are disabled. The monitor only logs.
- prox1 is on Proxmox 9.3.1 and kernel `7.0.14-30-pve`. The NVIDIA driver is not loaded, so Jellyfin stays stopped and Plex has no GPU.
- `ssh` to prox2 (`10.92.0.6`) has no route from this Mac. `qs-primary` answered on 2026-12-14.

## Exact Next Command
```bash
# Monday open: confirm the five equity OPG sells filled and the OPEN rows closed.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

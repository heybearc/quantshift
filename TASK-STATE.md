# QuantShift Task State

**Last updated:** 2026-12-13
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — shadow book on the Cursor plan, new clock 2026-12-15

---

## Current Task
**Phase 1.5.9 paper validation.** The 2026-11-06 window failed (42.5% win rate, drawdown fine). New clock is 2026-12-15 through about 2027-01-12. Gate unchanged: at least 10 closes across equity, Coinbase, and Kraken from washout, volatility break, and Kraken band snap; win rate at least 45%; drawdown under 20%. Do not loosen those gates. Do not start live capital. Do not start CT101.

The five equity longs (NVDA, MSFT, DIA, SPY, IWM) have Monday 2026-12-14 OPG sells. Those closes are the reset and do not count toward the new window.

`ca60923` asks the shadow book through the Cursor plan (`composer-2.5`, no tools) and adds the daily trend (5, 20, and 60 day move, plus range position) beside the decision bar. Equity still decides once a day, two new names max. Crypto still decides on the finished 15-minute bar. The shadow book never sends a broker order.

### What I'm doing right now
`ca60923` is pushed to `main`. Standby deploy failed: SSH to `10.92.3.30` timed out. Bot host `qs-primary` (`10.92.3.27`) timed out the same way, so `CURSOR_API_KEY` is not on the bots and `cursor-sdk` is not installed there. Last code on CT100 and on STANDBY is `2a01166`. The only shadow journal row is the sprint hold "model key is not set".

### Recent completions
- ✅ 2026-12-13: shadow book calls Cursor (`composer-2.5`, tools off) and carries the daily trend. Commit `ca60923`. Eight shadow tests passed. Not deployed.
- ✅ 2026-12-12: shadow ledger shipped (`2a01166`) and pulled on CT100. Sprint journaled a hold because no model key was set. Coinbase and Kraken main wrote no shadow row after that restart.
- ✅ 2026-12-12: window scored and failed. OPG sells queued. Kraken ghost OPEN rows voided. Sprint cannot re-enter the same 15-minute bar after a stop. Clock moved to 2026-12-15 (`4bf9eab`).

### Next steps
1. When `10.92` answers: install `cursor-sdk==1.6.0` in `/opt/quantshift/venv`, put `CURSOR_API_KEY` in a root-only env file for the four units (do not commit it), pull `ca60923`, restart the four bots, and confirm a `shadow_decisions` row whose model is `composer-2.5`.
2. Deploy `ca60923` to STANDBY (`runMigrations` false). Do not switch traffic.
3. Monday open: confirm the five OPG sells filled and the five equity OPEN rows closed. They are outside the scored window.
4. If Coinbase or Kraken main still write no shadow row after the restart, find where `generate_signals` returns before the sheet is stored.

## Known Issues
- undeployed work on branch main (`ca60923`). SSH to `10.92.3.30` and `10.92.3.27` timed out on 2026-12-13. Next action is `deploy_to_standby` for quantshift, then pull and restart CT100, before new feature work.
- A quiet hour still produces no order until the hour is finished, the bar is in a squeeze, and price breaks a pivot. That gate stays as it is for this window.
- Equity pets the watchdog while it loads bars. A start that never reaches that loop can still be killed at 90 seconds. Coinbase startup can still exceed the watchdog.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- CT101 is not a spare that can take the books. Code is `ab7c61e`, the sprint unit is missing, Redis is a read-only replica, and the bot units are disabled. The monitor only logs.
- prox1 is on Proxmox 9.3.1 and kernel `7.0.14-30-pve`. The NVIDIA driver is not loaded, so Jellyfin stays stopped and Plex has no GPU.
- `ssh` to prox2 (`10.92.0.6`) has no route from this Mac. On 2026-12-13 `qs-primary` also timed out.

## Exact Next Command
```bash
ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

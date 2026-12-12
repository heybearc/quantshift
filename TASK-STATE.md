# QuantShift Task State

**Last updated:** 2026-12-12
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — score the 2026-11-06 window

---

## Current Task
**Phase 1.5.9 paper validation** — clock stays 2026-11-06. The calendar window ended about 2026-12-04. Do not start live capital until the window is scored. Do not restart the clock. Do not start CT101.

LIVE is green `10.92.3.30` on `24ff50d` (v1.21.0). STANDBY is blue `10.92.3.29` on the same commit. Bot code on CT100 is `2b66857`. CT100 is running. CT101 stays stopped with `onboot` off. Equity, Coinbase, Kraken, and Kraken Sprint are primary. The equity process journals the seven older strategies and still sends only the washout and the volatility break. Equity decides from the last finished daily bar.

### What I'm doing right now
The books are still running. At 2026-12-12 12:40 UTC, equity was $111,613 with the same five longs (DIA, IWM, MSFT, NVDA, SPY) and about −$1,553 unrealized. Crypto was $10,032 flat. Kraken was $5,002 flat. Kraken Sprint was $4,897 flat. Crypto closed one trade on 2026-12-08 for about −$12. Equity has no close since the 2026-11-27 restart.

### Recent completions
- ✅ 2026-12-12: heartbeats current. Same five equity longs. One crypto close since the restart.
- ✅ 2026-11-30: paper books still primary. No fills since the Friday restart.
- ✅ 2026-11-27: started CT100 on prox2 and set `onboot` on. CT101 stayed stopped.

### Next steps
1. Score the 2026-11-06 through 2026-12-04 paper window for equity, Coinbase, and Kraken. Do not start Phase 1.5.10 in that step.
2. Keep CT101 stopped. Do not restart the paper clock.
3. Leave the estimated cost beside the result until a live decision.

## Known Issues
- A quiet hour still produces no order until the hour is finished, the bar is in a squeeze, and price breaks a pivot. That gate was left as it is.
- Equity pets the watchdog while it loads bars. A start that never reaches that loop can still be killed at 90 seconds. Coinbase startup can still exceed the watchdog.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- CT101 is not a spare that can take the books. Code is `ab7c61e`, the sprint unit is missing, Redis is a read-only replica, and the bot units are disabled. The monitor only logs.
- prox1 is on Proxmox 9.3.1 and kernel `7.0.14-30-pve`. The NVIDIA driver is not loaded, so Jellyfin stays stopped and Plex has no GPU.
- Kraken has old OPEN trade rows and no open positions. The live book is flat cash. Do not treat those rows as a position.
- `ssh` to prox2 (`10.92.0.6`) has no route from this Mac. `qs-primary` still answers.

## Exact Next Command
```bash
ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'systemctl is-active quantshift-equity quantshift-crypto quantshift-kraken quantshift-kraken-sprint'
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

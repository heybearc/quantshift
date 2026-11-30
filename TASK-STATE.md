# QuantShift Task State

**Last updated:** 2026-11-30
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — clock restarted 2026-11-06

---

## Current Task
**Phase 1.5.9 paper validation** — clock restarted 2026-11-06. The 2026-10-19 window was discarded because the trade table never stored a close. Do not start live capital. Window runs through about 2026-12-04.

LIVE is green `10.92.3.30` on `24ff50d` (v1.21.0). STANDBY is blue `10.92.3.29` on the same commit. Bot code on CT100 is `2b66857`. CT100 is running on prox2 with `onboot` on. CT101 stays stopped with `onboot` off. Equity, Coinbase, Kraken, and Kraken Sprint are primary. The equity process journals the seven older strategies and still sends only the washout and the volatility break. Equity decides from the last finished daily bar. Do not restart the paper clock.

### What I'm doing right now
Watching the paper books. At 2026-11-30 19:52 UTC, equity was $113,001 with five longs (DIA, IWM, MSFT, NVDA, SPY) and about −$165 unrealized. Crypto was $10,044 flat. Kraken was $5,002 flat. Kraken Sprint was $4,897 flat. Nothing has filled since the 2026-11-27 restart. The contest stays loaded. Shadows do not send orders.

### Recent completions
- ✅ 2026-11-30: paper books still primary. Heartbeats were current. No new fills since Friday.
- ✅ 2026-11-27: started CT100 on prox2 and set `onboot` on. CT101 stayed stopped. Equity and crypto each hit the 90-second watchdog twice, then stayed up. Kraken and Kraken Sprint stayed up after one restart.
- ✅ Shipped v1.21.0 (`24ff50d`) to green LIVE and synced blue. Research and a watched symbol do not place an order.

### Next steps
1. Keep watching the paper books through about 2026-12-04. Score closed trades on equity, Coinbase, and Kraken. Do not restart the paper clock. Do not start CT101.
2. Check whether Monday's finished daily bar produced an equity washout or volatility-break order.
3. See whether Coinbase opens a washout or a volatility break. Score Kraken's band snap on its own.
4. Do not start Phase 1.5.10 live capital until four clean weeks pass.
5. Leave the estimated cost beside the result. Putting that cost inside the fill waits until this window ends.

## Known Issues
- A quiet hour still produces no order until the hour is finished, the bar is in a squeeze, and price breaks a pivot. That gate was left as it is.
- Equity pets the watchdog while it loads bars. A start that never reaches that loop can still be killed at 90 seconds. The 2026-11-27 start did that twice, then stayed up. Coinbase startup can still exceed the watchdog.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- CT101 is not a spare that can take the books. Code is `ab7c61e`, the sprint unit is missing, Redis is a read-only replica, and the bot units are disabled. The monitor only logs.
- prox1 is on Proxmox 9.3.1 and kernel `7.0.14-30-pve`. The NVIDIA driver is not loaded, so Jellyfin stays stopped and Plex has no GPU.
- Kraken has old OPEN trade rows and no open positions. The live book is flat cash. Do not treat those rows as a position.

## Exact Next Command
```bash
ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'systemctl is-active quantshift-equity quantshift-crypto quantshift-kraken quantshift-kraken-sprint'
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

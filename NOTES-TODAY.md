---
date: 2026-12-18
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Paper window opened 2026-12-18. Score expectancy after costs. Win rate is diagnostic.

### Discoveries / Notes
- v1.22.2 is LIVE on blue. Green is STANDBY on the same version. CT100 is on `c5cc9ba`.
- On 2026-12-16 and 2026-12-17 the equity, Coinbase, Kraken, and sprint services were active with fresh heartbeats.
- On 2026-12-17 the house trades table had no open row and no trade touched since Dec 15. The gate is 0 closes toward 10.
- Shadow crypto books were down $229 on $20,000 at 3:33pm ET on Dec 17. Kraken had traded 287 of 324 bars and was down $107.
- Equity's shadow book sold TTWO on the Dec 16 daily bar and was still long META, GE, and AVGO. That mark was $964 under the Dec 15 entry snapshot.
- Lifetime closed paper P&L in the trades table was -$1,653. Those closes are older than this window.
- v1.23.0 (`34596a5`) is on STANDBY green. Trading tests 51/51 passed. LIVE is still blue on v1.22.2.
- CT100 is on `34596a5`. Equity, Coinbase, Kraken, and sprint are active with fresh heartbeats.
- D-QS-035 records the expectancy gate and the 2026-12-18 paper clock.
- `journalctl` on CT100 hung after the bot restart. Heartbeats and regime rows were used instead.
- Costs are deducted in the Evaluation score and still not taken from paper cash.

### Decisions to Promote
- D-QS-035 is recorded. The shadow book was not retuned.

### Blockers / Risks
- The new window has no scored close yet. Do not count the five Monday equity closes.
- Kraken's shadow book changes names on almost every 15-minute bar. That pace is the thing to watch. Do not retune from this sample.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'`

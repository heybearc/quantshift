---
date: 2026-12-12
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Score the 2026-11-06 paper window before any live capital

### Discoveries / Notes
- At 2026-12-12 12:40 UTC the four books were primary. Equity $111,613, five longs, about −$1,553 unrealized. Crypto $10,032. Kraken $5,002. Kraken Sprint $4,897.
- Crypto closed one trade on 2026-12-08 for about −$12. Equity has no close since the 2026-11-27 restart. The five longs are still DIA, IWM, MSFT, NVDA, and SPY.
- The calendar window ended about 2026-12-04. The clock stays 2026-11-06.

### Decisions to Promote
- None.

### Blockers / Risks
- Live capital stays off until the window is scored.
- ssh to prox2 (10.92.0.6) has no route from this Mac. qs-primary still answers.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'systemctl is-active quantshift-equity quantshift-crypto quantshift-kraken quantshift-kraken-sprint'` 

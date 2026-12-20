---
date: 2026-12-20
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Paper window opened 2026-12-18. Score house expectancy after costs. Watch the AI house book on STANDBY.

### Discoveries / Notes
- LIVE is green on `622d819`. STANDBY is blue on `ca4c2a9` with the AI house book. CT100 is on `ca4c2a9`.
- D-QS-036 records the AI house book. AI closes do not count toward the house gate.
- On 2026-12-19 Coinbase AI opened 9 paper positions, Kraken AI 6, and sprint AI 6. Equity AI waits for a finished daily bar.
- Crypto and equity logs grew to 2.9G and 1.5G and stalled those bots in I/O wait. Live logs were truncated.
- Playwright against STANDBY HTTP failed because login cookies are Secure. Direct API checks passed.
- `journalctl` on CT100 still hangs. Use heartbeats instead.

### Decisions to Promote
- D-QS-036 is recorded.

### Blockers / Risks
- The house window still needs scored closes. Do not count AI closes toward the house gate.
- Do not start live capital. `/release` only when asked.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'`
- STANDBY: `http://10.92.3.29:3001`

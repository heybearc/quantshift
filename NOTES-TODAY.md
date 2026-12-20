---
date: 2026-12-20
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Paper window opened 2026-12-18. Score house expectancy after costs. Watch the slower AI house book on STANDBY.

### Discoveries / Notes
- LIVE is blue on `14cbd9c` (v1.24.0). STANDBY is green on `ab4183a`. CT100 is on `ab4183a`.
- D-QS-036 records the AI house book. D-QS-037 records the slower crypto rails and the after-close equity decision.
- Equity AI judged Friday's bar `2026-12-18` at 12:25 UTC after the close. Coinbase quiet hour: 15/15 names had no squeeze, no washout, and no band snap.
- CT100 logrotate is installed. Leftover logs compressed from 3.7G to 241M.
- Playwright against STANDBY HTTPS passed for the quiet-hour diagnostics.
- `journalctl` on CT100 still hangs. Use heartbeats instead.

### Decisions to Promote
- D-QS-036 is recorded.
- D-QS-037 is recorded.

### Blockers / Risks
- The house window still needs scored closes. Do not count AI closes toward the house gate.
- Do not start live capital. `/release` only when asked.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'`
- STANDBY: `https://green.quantshift.io`

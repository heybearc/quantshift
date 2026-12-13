---
date: 2026-12-13
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Get `ca60923` onto STANDBY and the four bots, with the Cursor key on CT100

### Discoveries / Notes
- The quote-builder key is `CURSOR_API_KEY`. This account can run 57 model ids, including `composer-2.5` and `grok-4.7`. An unknown id is rejected.
- Shadow book default is `composer-2.5`, tools off, temp cwd. `SHADOW_MODEL_NAME` switches the id.
- Each name now carries `change_5`, `change_20`, `change_60`, and `range_pos` from the daily bars. Equity still decides once a day. Crypto still decides on the 15-minute bar.
- Eight shadow tests passed. `ca60923` is on GitHub. Standby deploy did not start.

### Decisions to Promote
- None. D-QS-032 already records the Cursor plan and the daily trend.

### Blockers / Risks
- SSH to `10.92.3.30` and `qs-primary` (`10.92.3.27`) timed out. The key is not on the bots. `cursor-sdk` is not installed there. Last running code is `2a01166`.
- The only shadow row so far is the sprint hold "model key is not set". Coinbase and Kraken main wrote no row after the 2026-12-12 restart.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'`

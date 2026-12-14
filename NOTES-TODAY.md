---
date: 2026-12-13
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Get the shadow book running on CT100. The dashboard is already on v1.22.0.

### Discoveries / Notes
- The quote-builder key is `CURSOR_API_KEY`. This account can run 57 model ids, including `composer-2.5` and `grok-4.7`. An unknown id is rejected.
- Shadow book default is `composer-2.5`, tools off, temp cwd. `SHADOW_MODEL_NAME` switches the id.
- Each name now carries `change_5`, `change_20`, `change_60`, and `range_pos` from the daily bars. Equity still decides once a day. Crypto still decides on the 15-minute bar.
- v1.22.0 (`3cf388f`) is LIVE on blue and STANDBY on green. Trading gate 48/48 plus the shadow-book check passed. Composer stays the trial model. Grok 4.7 is the fallback after there is a journal to score (D-QS-033).
- Three crypto books on every 15-minute bar is about 2,000 agent runs a week on the same key as the quote builder.
- Playwright reports under `apps/web/` were still tracked and blocked the qa-01 gate. They are gitignored now.

### Decisions to Promote
- D-QS-033 recorded: try `composer-2.5`, switch to `grok-4.7` only if the journal or the weekly pool is weak.

### Blockers / Risks
- [2026-12-14] The key is on CT100 in `/etc/quantshift/shadow.env` (mode 600). `cursor-sdk==1.6.0` is in the venv. Kraken main journaled `composer-2.5`.
- Equity and Coinbase need a 10-minute watchdog. FinBERT loads longer than 90 seconds, and the first heartbeat is after that load.
- Coinbase `generate_signals` threw `IndexError` in `predict_regime` (`index 3` on a 3-class model) and the executor returned before the shadow sheet. Fixed in `01f8c25`. Coinbase then journaled `composer-2.5`.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'`

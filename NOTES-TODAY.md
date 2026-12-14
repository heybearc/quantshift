---
date: 2026-12-14
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Paper window starts 2026-12-15. v1.22.2 is LIVE on blue.

### Discoveries / Notes
- Kraken, sprint, and Coinbase wrote `composer-2.5` shadow rows. The key is in `/etc/quantshift/shadow.env`. `cursor-sdk==1.6.0` is installed. CT100 is on `126c5d5`.
- Coinbase threw in `predict_regime` because a class label was used as a probability index. Fixed in `01f8c25`.
- Equity and Coinbase need a 10-minute watchdog. FinBERT loads longer than 90 seconds.
- Two standby deploys updated green only. LIVE stayed blue. The release path is `/ship`, then `/sync`.
- Governance submodule is `7bd0a25` (`0a57e3c`). No promotions. That commit was not deployed.
- v1.22.1 shipped. LIVE is green. STANDBY is blue, both at `20eb244` before the close commit.
- The five Monday opening sells expired unfilled. Market sells closed NVDA, MSFT, DIA, SPY, and IWM. Journal rows are closed and stay outside the new window.
- My book Close sells only the held size during an open session (`c5cc9ba`, D-QS-034). Equity bot on CT100 restarted at the same commit and retries an expired opening sell.
- v1.22.2 shipped. Full suite 119/119 plus the Close test passed on blue. Traffic is blue. Green sync follows.

### Decisions to Promote
- D-QS-034 recorded: personal Close is reduce-only; house books stay automated.

### Blockers / Risks
- Equity has not journaled a new-window trade. It waits for a finished daily bar. The Monday sells are outside the scored window.
- My book Close is not on LIVE until `/ship`.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'` 

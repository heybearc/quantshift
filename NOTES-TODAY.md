---
date: 2026-12-14
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Monday open: confirm the five equity OPG sells. Shadow book is already journaling.

### Discoveries / Notes
- Kraken, sprint, and Coinbase wrote `composer-2.5` shadow rows. The key is in `/etc/quantshift/shadow.env`. `cursor-sdk==1.6.0` is installed. CT100 is on `126c5d5`.
- Coinbase threw in `predict_regime` because a class label was used as a probability index. Fixed in `01f8c25`.
- Equity and Coinbase need a 10-minute watchdog. FinBERT loads longer than 90 seconds.
- Two standby deploys updated green only. LIVE stayed blue. The release path is `/ship`, then `/sync`.
- Governance submodule is `7bd0a25` (`0a57e3c`). No promotions. That commit was not deployed.

### Decisions to Promote
- 

### Blockers / Risks
- Equity has not journaled. It waits for a finished daily bar. The Monday sells are outside the scored window.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'` 

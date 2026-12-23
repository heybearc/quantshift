---
date: 2026-12-23
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Paper window opened 2026-12-18. Score house expectancy after costs.

### Discoveries / Notes
- v1.24.1 is LIVE on green (`9fa1103`). Blue is synced. CT100 is on `9fa1103`.
- `quantshift.io` is fully on Cloudflare Cloudigan Lab. Zone is Active. Registrar is Cloudflare, Inc. Registration status is `active`, locked, auto-renew on, expiry 2028-01-26.
- Transfer completed 2026-12-22. Nameservers remain `kami.ns.cloudflare.com` and `major.ns.cloudflare.com`.
- LIVE `https://quantshift.io/login`, `www`, `blue`, and `green` returned HTTP 200.

### Decisions to Promote
- Promoted: D-QS-038. QuantShift is pre-production. v2 stays offline on `feature/v2-offline`.

### Blockers / Risks
- v2 QS-00 through QS-03 are local and uncommitted on `feature/v2-offline`. `.no-auto-deploy` is set. Do not deploy to v1 STANDBY.
- Do not start live capital.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).

### Links / Commands
- LIVE: `https://quantshift.io`
- STANDBY: `https://blue.quantshift.io` 

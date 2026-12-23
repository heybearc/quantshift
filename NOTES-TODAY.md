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
- v2 hosts: CT209 `v2-quantshift-blue` `10.92.3.104` prox3; CT210 `v2-quantshift-green` `10.92.3.105` prox2. PM2 `v2-quantshift-web` on `:3001`.
- Public DNS: Cloudflare CNAME `v2.quantshift.io` → `quantshift.io`, DNS-only. Internal Technitium A → `10.92.3.3`.
- NPM host 144 forwards `v2.quantshift.io` to `10.92.3.104:3001` with Let's Encrypt. HAProxy was not changed.
- LIVE `https://quantshift.io` still serves v1 after the v2 hostname went up.

### Decisions to Promote
- Promoted: D-QS-038. QuantShift is pre-production. v2 stays offline on `feature/v2-offline`.
- Promoted: D-QS-039. Freeze v1 as `v1-final` and `archive/v1`. Keep the GitHub repo.
- Promoted: D-QS-040. v2 test site is `https://v2.quantshift.io` on CT209/CT210. Apex stays v1.

### Blockers / Risks
- v2 QS-00 through QS-04 are local and uncommitted on `feature/v2-offline`. `.no-auto-deploy` is set. Do not deploy to v1 STANDBY.
- v1 DB dump, CT snapshots, private env copies, and restore drill are still outstanding. Do not park v1 yet.
- Do not start live capital.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io`
- STANDBY: `https://blue.quantshift.io`
- v2 test: `https://v2.quantshift.io` 

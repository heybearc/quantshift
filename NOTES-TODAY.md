---
date: 2026-12-23
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- v1 paper window retired incomplete on 2026-12-23 when v1 was parked.

### Discoveries / Notes
- v1.24.1 is LIVE on green (`9fa1103`). Blue is synced. CT100 is on `9fa1103`.
- `quantshift.io` is fully on Cloudflare Cloudigan Lab. Zone is Active. Registrar is Cloudflare, Inc. Registration status is `active`, locked, auto-renew on, expiry 2028-01-26.
- Transfer completed 2026-12-22. Nameservers remain `kami.ns.cloudflare.com` and `major.ns.cloudflare.com`.
- LIVE `https://quantshift.io/login`, `www`, `blue`, and `green` returned HTTP 200.
- v2 hosts: CT209 `v2-quantshift-blue` `10.92.3.104` prox3; CT210 `v2-quantshift-green` `10.92.3.105` prox2. PM2 `v2-quantshift-web` on `:3001`.
- Public DNS: Cloudflare CNAME `v2.quantshift.io` → `quantshift.io`, DNS-only. Internal Technitium A → `10.92.3.3`.
- NPM host 144 forwards `v2.quantshift.io` to `10.92.3.104:3001` with Let's Encrypt. HAProxy was not changed.
- LIVE `https://quantshift.io` served v1 after the v2 hostname went up. After D-QS-041 it serves v2.
- v1 backups: dump `quantshift-20261223-123841.dump`, snapshots `v1-retire-20261223`, PBS archives for CT100/101/137/138. Restore drill booted CT137 backup on temporary CT211, then destroyed it.
- v1 parked 2026-12-23. Apex `https://quantshift.io/labs` serves v2. LIVE CT210, STANDBY CT209. CT100/101/137/138 powered off. Database and GitHub repo kept.
- Browser check on apex Labs: Reset returned `$10000.00`; Replay finished at event 10/10 and `$9998.97`. `/labs/research`, `/governance`, and `/command` returned HTTP 200.
- Watchdog will not restart qs-* hosts. Prometheus no longer scrapes parked v1. Uptime Kuma pings for CT100/137/138 are paused. Public `quantshift.io` monitor stayed active.
- MCP `quantshift` still maps to parked CT137/CT138. Do not run `deploy_to_standby quantshift` until a v2 deploy path exists.

### Decisions to Promote
- Promoted: D-QS-038. QuantShift is pre-production. v2 stays offline on `feature/v2-offline`.
- Promoted: D-QS-039. Freeze v1 as `v1-final` and `archive/v1`. Keep the GitHub repo.
- Promoted: D-QS-040. v2 test site is `https://v2.quantshift.io` on CT209/CT210. Apex stays v1.
- Promoted: D-QS-041. Park v1 and serve `quantshift.io` from v2.

### Blockers / Risks
- v2 QS-00 through QS-04 are local and uncommitted on `feature/v2-offline`. `.no-auto-deploy` is set. Do not deploy to v1 STANDBY.
- MCP `quantshift` still maps to parked CT137/CT138. Do not run `deploy_to_standby quantshift`.
- Do not start live capital.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/labs`
- STANDBY: `https://blue.quantshift.io/labs`
- v2 test: `https://v2.quantshift.io/labs` 

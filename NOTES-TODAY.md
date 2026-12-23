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
- MCP `quantshift` now maps BLUE CT209 `10.92.3.104` and GREEN CT210 `10.92.3.105`. Health path `/labs`. Hosts clone `/opt/quantshift` on `feature/v2-offline`.
- 2026-12-23: CT209 and CT210 upgraded to Ubuntu 26.04.1 LTS, Node 26.15.1, npm 11.21.3, PM2 7.1.4, git 2.53.0. Unattended-upgrades enabled. Snapshots `v2-pre-os-upgrade-20261223` remain. Apex, blue, and green `/labs` returned HTTP 200 after the upgrade. Next.js remains 14.2.35.
- 2026-12-23: CT209 and CT210 now run Labs `58cf89b` with Next.js 16.5.3, React 19.3.1, Tailwind 4.3.5, TypeScript 6.0.3, and ESLint 10.17.0. node_exporter 1.13.1 and Grafana Alloy 1.23.0 are active. Prometheus scrapes both hosts. Reset returned `$10000.00`; Replay finished at event 10/10 and `$9998.97`.
- 2026-12-23: QS-05 experiments are done locally on `/Users/cory/Projects/quantshift-v2`. Six books: cash 0.00, classic -1.03, autonomous -1.03, house -5.50, architect -12.08, BTC -44.46. Moonshot kept win/loss/no-trade/zero/timeout. Arena gemini timeout stayed visible; grok after inference -1.83. Pytest 46 passed. Local Labs verified on port 3012. Uncommitted because `.no-auto-deploy`.
- 2026-12-23: QS-06 governance is done locally on `/Users/cory/Projects/quantshift-v2`. Candidate 184 sample +3.44 stays blocked while validation is pending. Classic champion sample -4.51. Rejection links to E-185. Pytest 58 passed. Local Governance pages verified on port 3012. Uncommitted because `.no-auto-deploy`.

### Decisions to Promote
- Promoted: D-QS-038. QuantShift is pre-production. v2 stays offline on `feature/v2-offline`.
- Promoted: D-QS-039. Freeze v1 as `v1-final` and `archive/v1`. Keep the GitHub repo.
- Promoted: D-QS-040. v2 test site is `https://v2.quantshift.io` on CT209/CT210. Apex stays v1.
- Promoted: D-QS-041. Park v1 and serve `quantshift.io` from v2.
- Promoted: D-QS-042. v2 hosts run latest stable Ubuntu LTS and Node LTS.
- Promoted: D-QS-043. v2 Labs runs current stable Next.js, React, and Tailwind.
- Promoted: D-QS-044. QS-05 experiment slate stays scripted and simulation-only.
- Promoted: D-QS-045. QS-06 governance stays scripted and simulation-only.

### Blockers / Risks
- v2 QS-00 through QS-04 plus the Labs stack upgrade are hosted at `feature/v2-offline` `58cf89b`. QS-05 and QS-06 are local and uncommitted on the v2 worktree. CT209/CT210 clone `/opt/quantshift` and serve `/opt/quantshift/v2/apps/web`.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`. TypeScript 7.1.2 is current but not compatible with that lint config.
- STANDBY deploy pulls `feature/v2-offline`. Do not pull v1 `main` onto CT209/CT210.
- Do not start live capital.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/labs`
- STANDBY: `https://blue.quantshift.io/labs`
- v2 test: `https://v2.quantshift.io/labs` 

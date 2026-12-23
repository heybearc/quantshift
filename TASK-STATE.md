# QuantShift Task State

**Last updated:** 2026-12-23
**Current branch:** main
**Working on:** QuantShift v2 live test site is up; v1 retirement backups are next

---

## Current Task
**QuantShift v2, simulation only.** D-QS-038 through D-QS-040: freeze v1, host v2 on dedicated containers, keep `quantshift.io` on v1 LIVE. QS-00 through QS-04 are implemented on `feature/v2-offline` in `/Users/cory/Projects/quantshift-v2` and are not committed. The v2 Labs UI is live at `https://v2.quantshift.io`. Do not start live capital. Do not start CT101. Do not deploy v2 to the v1 blue/green hosts.

### What I'm doing right now
v1 is frozen: tag `v1-final` at `9fa1103`, branch `archive/v1` at `4c8f0de`, both on origin. v2 test hosts are CT209 `v2-quantshift-blue` (`10.92.3.104`) and CT210 `v2-quantshift-green` (`10.92.3.105`). NPM proxies `v2.quantshift.io` to blue `:3001`. LIVE `https://quantshift.io` still serves v1. Next gate is v1 backups before park/offboard.

### Recent completions
- ✅ 2026-12-23: Live v2 test site at `https://v2.quantshift.io` on dedicated CT209/CT210. Apex stays v1.
- ✅ 2026-12-23: Pushed `v1-final` (`9fa1103`) and `archive/v1` (`4c8f0de`).
- ✅ 2026-12-23: Recovery point at `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23`. v2 worktree created from `a4a0694`.
- ✅ 2026-12-23: Offline simulator, journal, evaluator, Labs terminal, and QS-04 research loop.
- ✅ 2026-12-22: `quantshift.io` registrar transfer completed. Registry shows Cloudflare, Inc.

### Next steps
1. Finish v1 retirement backups: Postgres dump, CT snapshots, private env copies, and a restore drill. Do not park v1 until those exist.
2. After backups, park/offboard v1 and scrub leftover references. Do not run the Level B archive script that archives the GitHub repo.
3. Continue QS-05 on the v2 worktree after the backup gate. Stay simulation-only.
4. Commit the v2 tree on `feature/v2-offline` only when asked. Do not deploy it to v1 STANDBY.

## Known Issues
- undeployed work on branch `feature/v2-offline` — v2 tree is uncommitted; `.no-auto-deploy` is set; v1 STANDBY is not a v2 target. The live test site was rsynced onto CT209/CT210.
- v1 DB, credentials, CT snapshots, and scheduler backups are still outstanding.
- CT101 is not a spare that can take the books.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).

## Exact Next Command
```bash
# Finish v1 backups (pg_dump, CT snapshots, private env copies, restore drill). Keep https://v2.quantshift.io as the v2 test URL and https://quantshift.io on v1. Do not start live capital. Do not park v1 yet.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

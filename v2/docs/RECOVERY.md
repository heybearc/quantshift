# QuantShift v1 recovery point

Recorded 2026-12-23 before any v2 implementation files were added.

## Source revisions

| Item | Value |
|---|---|
| Root commit | `a4a0694dc95c130d312fdc4e10a4853ce3bb0435` |
| Root branch at freeze | `main` tracking `origin/main` |
| Submodule `.cloudy-work` | `7bd0a25c27aae2931f91572818f52714ac5ed56c` |
| Private recovery folder | `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23` |
| v2 worktree | `/Users/cory/Projects/quantshift-v2` on `feature/v2-offline` |

## Dirty work preserved on the original checkout

The original tree `/Users/cory/Projects/quantshift` was left dirty and on `main`:

- `NOTES-TODAY.md`
- `PLAN.md`
- `TASK-STATE.md`
- `.cloudy-work` with four modified knowledge files

Those dirty copies, diffs, and git bundles live only in the private recovery folder. They are not part of the v2 application.

## Restore check performed

1. Clone `quantshift-a4a0694.bundle` and confirm `HEAD` is `a4a0694`.
2. Clone `cloudy-work-7bd0a25.bundle` and confirm `HEAD` is `7bd0a25`.
3. Re-apply the dirty root notes and dirty submodule files.
4. Byte-compare restored files with the original dirty checkout.

Result: restore matched. Original checkout status after worktree creation remained dirty on `main`.

## Backup classes completed 2026-12-23

Private recovery folder now also holds:

- Postgres dump of `quantshift` and role dump
- Proxmox snapshots `v1-retire-20261223` and PBS vzdump archives for CT100, CT101, CT137, CT138
- Host env copies, CT100 crontab/systemd units, PM2 dumps, HAProxy config, Cloudflare record list
- Restore drill evidence: dump restored, tag checkout matched LIVE, CT137 PBS archive booted on temporary CT211

See `/Users/cory/Projects/quantshift-v1-recovery-2026-12-23/manifest/BACKUP-GATES.md`. v1 remains running. Park and offboard still wait on a separate retirement decision.

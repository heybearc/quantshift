# Release testing

QuantShift v2 is the simulation Labs site on CT209/CT210. Parked v1 login, dashboard, and bot checks are not the release gate.

## Every bump, on STANDBY

```bash
RELEASE_BASE_URL=https://<standby-host> bash scripts/release-test.sh gate
```

The gate checks `/labs`, Reset and Replay, `/api/version`, and that Command still refuses live capital.

Then run the area the change touched:

| Change | Command |
|---|---|
| Labs, research, experiments, governance, registry, Command | `bash scripts/release-test.sh labs` |

`labs` includes the gate. Do not pick individual tests at release time.

## Full suite

```bash
RELEASE_BASE_URL=https://<standby-host> bash scripts/release-test.sh full
```

Run this on a schedule, and before a release that changes routing or the fixture contract. A failed full run blocks the next release even when the gate was green.

## What a green gate does not prove

A passing gate means STANDBY Labs loads and the current simulation pages render. It does not prove QS-07 Command operation, and it does not start live capital.

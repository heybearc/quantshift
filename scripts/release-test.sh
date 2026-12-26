#!/bin/bash
# Release testing for QuantShift v2 Labs.
# Usage: scripts/release-test.sh [gate|labs|full|detect]
# Set RELEASE_BASE_URL to the current STANDBY URL. It wins over .env.test.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [ "$#" -eq 0 ]; then
  set -- gate
fi

if [[ -f .env.test ]]; then
  set -a
  # shellcheck disable=SC1091
  source <(grep -E '^[A-Za-z_][A-Za-z0-9_]*=' .env.test)
  set +a
fi

if [[ -n "${RELEASE_BASE_URL:-}" ]]; then
  export BASE_URL="$RELEASE_BASE_URL"
fi

export BASE_URL="${BASE_URL:-http://localhost:3001}"

if [[ "${1:-}" == "detect" ]]; then
  base="${BASE_REV:?BASE_REV is required for detect}"
  names="$(git -C "$ROOT" diff --name-only "${base}..HEAD")"
  if printf '%s\n' "$names" | grep -Eq 'v2/apps/web/.*/(login|auth)|prisma/schema\.prisma'; then
    echo full
    exit 0
  fi
  if printf '%s\n' "$names" | grep -Eq '^v2/'; then
    echo "gate labs"
    exit 0
  fi
  echo gate
  exit 0
fi

if [ "$1" = "full" ]; then
  echo "Release tests (full) against $BASE_URL"
  export CI="${CI:-1}"
  exec npx playwright test --workers=1
fi

PATHS=(v2/apps/web/tests/release-gate.spec.ts)
for AREA in "$@"; do
  case "$AREA" in
    gate) ;;
    labs)
      PATHS+=(
        v2/apps/web/tests/labs-pages.spec.ts
        v2/apps/web/tests/qs03b-labs.spec.ts
        v2/apps/web/tests/generated-release-labs-experiments.spec.ts
        v2/apps/web/tests/generated-release-labs-governance.spec.ts
        v2/apps/web/tests/generated-release-labs-command.spec.ts
        v2/apps/web/tests/generated-release-labs-ops.spec.ts
        v2/apps/web/tests/generated-release-labs-qs03b.spec.ts
        v2/apps/web/tests/generated-release-labs-paper.spec.ts
        v2/apps/web/tests/generated-release-labs-live.spec.ts
        v2/apps/web/tests/generated-release-labs-live-payload.spec.ts
        v2/apps/web/tests/generated-release-labs-discover.spec.ts
        v2/apps/web/tests/generated-release-labs-discover-ship.spec.ts
        v2/apps/web/tests/generated-release-labs-universe.spec.ts
        v2/apps/web/tests/generated-release-labs-discover-accounting.spec.ts
        v2/apps/web/tests/generated-release-labs-qs03c.spec.ts
        v2/apps/web/tests/generated-release-labs-qs03c-ship.spec.ts
        v2/apps/web/tests/generated-release-r2-operating.spec.ts
        v2/apps/web/tests/terminal-navigation.spec.ts
        v2/apps/web/tests/generated-release-terminal.spec.ts
      )
      ;;
    *)
      echo "usage: scripts/release-test.sh [gate|labs|full|detect]" >&2
      exit 2
      ;;
  esac
done

echo "Release tests ($*) against $BASE_URL (${#PATHS[@]} files)"
exec npx playwright test "${PATHS[@]}" --workers=1

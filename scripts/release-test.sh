#!/bin/bash
# Release testing for QuantShift.
# Usage: scripts/release-test.sh [gate|auth|admin|trading|full]
# Set RELEASE_BASE_URL to the current STANDBY URL. It wins over .env.test.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/apps/web"

AREA="${1:-gate}"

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

if [[ "$AREA" == "detect" ]]; then
  base="${BASE_REV:?BASE_REV is required for detect}"
  names="$(git diff --name-only "${base}..HEAD")"
  if printf '%s\n' "$names" | grep -Eq 'packages/core/|apps/bots/|config/(crypto|kraken)|generated-release-(candle|volatility|trade-confident|band|crypto|kraken|books|equity|fill-cost)'; then
    echo trading
  elif printf '%s\n' "$names" | grep -Eq 'admin/'; then
    echo admin
  elif printf '%s\n' "$names" | grep -Eq 'auth|login'; then
    echo auth
  else
    echo gate
  fi
  exit 0
fi

echo "Release tests ($AREA) against $BASE_URL"

case "$AREA" in
  gate)
    exec npx playwright test tests/release-gate.spec.ts --workers=1
    ;;
  auth)
    exec npx playwright test tests/release-gate.spec.ts tests/auth-pages.spec.ts tests/generated-release-session.spec.ts tests/generated-release-bearer.spec.ts --workers=1
    ;;
  admin)
    exec npx playwright test tests/release-gate.spec.ts tests/admin-pages.spec.ts tests/generated-release-risk.spec.ts --workers=1
    ;;
  trading)
    exec npx playwright test tests/release-gate.spec.ts tests/trading-features.spec.ts tests/generated-release-monitoring.spec.ts tests/generated-release-regime.spec.ts tests/generated-release-performance.spec.ts tests/generated-release-kraken.spec.ts tests/generated-release-crypto.spec.ts tests/generated-release-equity-regime.spec.ts tests/generated-release-trade-confident.spec.ts tests/generated-release-volatility-break.spec.ts tests/generated-release-band-snap.spec.ts tests/generated-release-band-cooldown.spec.ts tests/generated-release-live-refresh.spec.ts tests/generated-release-books.spec.ts tests/generated-release-fill-cost.spec.ts tests/generated-release-candle-frames.spec.ts tests/generated-release-closed-trades.spec.ts tests/generated-release-kraken-sprint.spec.ts tests/generated-release-closed-bar.spec.ts tests/generated-release-regime-confidence.spec.ts tests/generated-release-position-close.spec.ts tests/generated-release-evaluation.spec.ts tests/generated-release-ai-house.spec.ts tests/generated-release-quiet-setups.spec.ts tests/generated-release-slow-ai.spec.ts --workers=1
    ;;
  full)
    export CI="${CI:-1}"
    exec npx playwright test --workers=1
    ;;
  *)
    echo "usage: scripts/release-test.sh [gate|auth|admin|trading|full]" >&2
    exit 2
    ;;
esac

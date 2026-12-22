# QuantShift Task State

**Last updated:** 2026-12-22
**Current branch:** main
**Working on:** Phase 1.5.9 paper validation — expectancy window open since 2026-12-18

---

## Current Task
**Phase 1.5.9 paper validation.** The 2026-12-15 window is closed. The new clock is 2026-12-18 through about 2027-01-15. Gate: at least 10 closes across equity, Coinbase, and Kraken from washout, volatility break, and Kraken band snap; expectancy after estimated costs positive; profit factor at least 1.3; drawdown under 15%. Win rate is diagnostic. The AI house book trades paper beside the rule books and does not count toward that gate. Do not start live capital. Do not start CT101.

### What I'm doing right now
LIVE is green on `9fa1103` (v1.24.1). STANDBY is blue on the same commit. CT100 is on `9fa1103`. CT101 stays stopped. No live capital. `quantshift.io` DNS is on Cloudflare Cloudigan Lab. The registrar transfer from Namecheap is pending.

### Recent completions
- ✅ 2026-12-20: v1.24.1 shipped to LIVE green and synced to blue. Trading gate 54/54. AI equity heartbeat stays fresh after the close.
- ✅ 2026-12-21: `quantshift.io` zone is Active on Cloudflare. Public records copied. Nameservers moved off Namecheap.

### Next steps
1. Keep the 2026-12-18 window running. Count only house closes from washout, volatility break, and Kraken band snap.
2. Watch whether the slower AI crypto books stop paying 40–60 bp on 15-minute churn. Do not add AI closes to the house gate.
3. Finish the Namecheap transfer: approve the transfer-out if it is still pending, then confirm Cloudflare Registrar owns `quantshift.io`.

## Known Issues
- CT101 is not a spare that can take the books.
- Live Kraken has order identity and no strategy cycle. Both Kraken books stay `simulation_mode: true`.
- `journalctl` on CT100 hung during the post-restart check. Heartbeats and regime rows were fresh without it.
- House setups are still quiet: Coinbase 15/15 names had no squeeze, no washout, and no band snap on the latest hour.
- Playwright against STANDBY HTTP failed because login cookies are `Secure`. HTTPS `https://blue.quantshift.io` is the current STANDBY URL.
- `quantshift.io` registrar transfer is pending. Registry still shows Namecheap until Cloudflare completes it.

## Exact Next Command
```bash
# Keep the 2026-12-18 paper window. Score house expectancy after costs. Watch the slower AI books. Finish the quantshift.io registrar transfer if it is still pending. Do not start live capital.
```

## Feedback
- Feedback items resolved: 0
- Feedback items promoted: 0
- Feedback items triaged: 0

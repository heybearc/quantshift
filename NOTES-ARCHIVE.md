---
purpose: Archive of rolled daily notes
---


## 2026-10-09

_Rolled from NOTES-TODAY.md_

---
date: 2026-10-09
purpose: Scratchpad for today's discoveries (promote on /end-day)
---

## Today

### Focus
- Crypto paper orders must not hit the live Coinbase account

### Discoveries / Notes
- `simulated_capital` only changed account sizing; `market_order` still went to Coinbase and returned `INSUFFICIENT_FUND`
- Paper mode now fills an in-memory book and refuses live Coinbase orders (`170831b`, CT100)
- Equity cap is `risk_management.max_positions` (10). A bad default of 5 trimmed the paper book on 2026-10-08
- HAProxy: `quantshift.io` → green. MCP `get_deployment_status` still reports blue LIVE

### Decisions to Promote
- Crypto paper trading stays off the live Coinbase account while `simulated_capital` is set

### Blockers / Risks
- Web STANDBY deploy blocked until MCP and HAProxy agree on LIVE
- Phase 1.5.9 clock restarts 2026-10-09; do not go live

### Links / Commands
- Commits: `479c00c`, `66f8474`, `170831b`

## 2026-10-16

_Rolled from NOTES-TODAY.md_

---
date: 2026-10-16
purpose: Scratchpad for today's discoveries (promote on /end-day)
---

## Today

### Focus
- Crypto and Kraken now trade the washout setup and a volatility break. Equity stays on its seven strategies.

### Discoveries / Notes
- v1.15.1, v1.16.0, and v1.17.0 shipped. Live is green (`f452a35`). Standby is blue. Both nodes match.
- Coinbase is long only. Kraken may short. No leverage. Open positions were not flattened.
- Position caps are 12 on Coinbase and 8 on Kraken. Cash limits still bind first.
- The paper-window clock stays 2026-10-13 through about 2026-11-10.

### Decisions to Promote
- Do not put the licensed chart source in the repo. The decision rules are reimplemented in Python.

### Blockers / Risks
- Trades will still be uncommon. A squeeze needs a finished hour and a pivot break.
- Kraken paper equity is below the $5,000 start. Do not reset the book to explain the gap.

### Links / Commands
- https://github.com/heybearc/quantshift/releases/tag/v1.17.0

## 2026-10-19

_Rolled from NOTES-TODAY.md_

---
date: 2026-10-16
purpose: Scratchpad for today's discoveries (promote on /end-day)
---

## Today

### Focus
- Band snap added as a third crypto/Kraken paper setup. Washout and volatility break stay. Clock stays on 2026-10-13.

### Discoveries / Notes
- 

### Decisions to Promote
- 

### Blockers / Risks
- 

### Links / Commands
- 

## 2026-10-19

- Postgres failed over at 02:00. Writable node is 10.92.3.31. VIP 10.92.3.23. Old host 10.92.3.21 is stopped. No replica.
- QuantShift web and the three bots use the VIP.
- Dashboard v1.18.4 is live on blue. Total P&L is closed plus open. Crypto start $10,000. Kraken start $5,000. Equity has no start.
- Unknown is a missing strategy label, not a setup. Left unfixed.
- Custom dashboards stay off the plan.
- No crypto or Kraken rule change.

## 2026-10-20

_Rolled from NOTES-TODAY.md_

---
date: 2026-10-19
purpose: Scratchpad for today's discoveries (promote on /end-day)
---

## Today

### Focus
- 

### Discoveries / Notes
- Coinbase left the 15-minute band snap. Kraken kept it and stands down when the volatility break wants the symbol. Paper clock restarted 2026-10-19. 

### Decisions to Promote
- 

### Blockers / Risks
- 

### Links / Commands
- 

## 2026-10-27

_Rolled from NOTES-TODAY.md_

---
date: 2026-10-27
purpose: Scratchpad for today's discoveries (promote on /end-day)
---

## Today

### Focus
- Paper window after the candle-frame fix, then the standby Kraken gap

### Discoveries / Notes
- Coinbase stayed flat overnight: 1,172 cycles, no orders. Kraken placed 18 band snaps and no washout or volatility break.
- The volatility break was silent because each host attached only one timeframe. Fixed in v1.18.6. The gates were not loosened.
- Standby had no Kraken service. Equity and crypto units were disabled. Redis on that host was its own master.
- Kraken on standby reached the loop in 3.2 seconds and stayed read-only. Equity and crypto were still loading the sentiment model at 45 seconds.
- v1.18.7 is green LIVE. Blue matches. Bot standby is on the same commit and its services are stopped.

### Decisions to Promote
- D-QS-022: fail over only when all three heartbeats are stale.

### Blockers / Risks
- Kraken is still under the $5,000 start. Do not reset it.
- No washout or volatility break has filled. Revisit the squeeze line only if none prints before about 2026-11-16.

### Links / Commands
- `bash scripts/bot-release-check.sh`

## 2026-11-30

_Rolled from NOTES-TODAY.md_

---
date: 2026-11-27
purpose: Scratchpad for today's discoveries (promote on /end-day)
---

## 2026-11-30 end-day

### Discoveries / Notes
- CT100 is running on prox2 with `onboot` on. CT101 stays stopped with `onboot` off. Paper clock stays 2026-11-06.
- At 19:52 UTC equity was $113,001 with five longs and about −$165 unrealized. Crypto $10,044, Kraken $5,002, Kraken Sprint $4,897, all flat. No fills since the 2026-11-27 restart.
- Urgent feedback: 0.

### Decisions to Promote
- None. Starting CT100 and setting `onboot` carried out the existing next step.

### Blockers / Risks
- Phase 1.5.10 stays closed until about 2026-12-04. CT101 cannot take the books.

## 2026-11-27 mid-day

### Discoveries / Notes
- Shipped v1.21.0 (`24ff50d`). LIVE is green `10.92.3.30`. STANDBY is blue `10.92.3.29`. Research and the live quote do not place an order.
- prox1 lost quorum at 7:04 AM ET on 2026-11-26 and the HA watchdog reset it twice. CT100 had no `onboot`, so the paper bots stayed stopped.
- Guests left prox1 except Plex and Jellyfin. Bot containers are stopped on prox2. prox1 is Proxmox 9.3.1, kernel `7.0.14-30-pve`.
- The NVIDIA driver did not build for that kernel. Jellyfin is stopped. Plex is running without the GPU.
- Paper books froze at 2026-11-26 12:05 UTC. Equity $112,741, five open longs, about −$425. Crypto $10,044, Kraken $5,002, Kraken Sprint $4,897. Urgent feedback: 0.

### Decisions to Promote
- None.

### Blockers / Risks
- Paper validation is paused until the primary bot container is started on prox2.
- GPU passthrough stays down until the NVIDIA driver matches kernel `7.0.14-30-pve`.

## 2026-11-25 mid-day

### Discoveries / Notes
- LIVE is blue `10.92.3.29` on `d05f654`. STANDBY is green `10.92.3.30` on `79f9683`.
- A watched symbol shows the session graph and the live quote. Research loads headlines, day/week/month change, and volume. Neither places an order.
- Contest remains loaded on CT100 at `2b66857`. Paper clock stays 2026-11-06. CT101 stayed stopped.
- `deploy_to_standby` said green had no PM2 process. `quantshift-green` was online and was restarted onto the new build.
- Urgent feedback: 0.

### Decisions to Promote
- None. Research stays off the house books.

### Blockers / Risks
- The public site does not have the research brief until a release.
- The standby deploy check can miss a running PM2 process.

## 2026-11-24

### Discoveries / Notes
- CT100 was stopped. It was started again and fast-forwarded `57b3635` → `2b66857`. Equity, Coinbase, Kraken, and Kraken Sprint are active. CT101 stayed stopped.
- Equity logged `strategy_contest_enabled` at 21:00 UTC. Live book is the washout and the volatility break. The seven older strategies are journaled only.
- The paper clock stays on 2026-11-06. Paper cash files were not reset. The first two equity starts hit the 90-second watchdog; the third stayed up.
- Symbols page can open a library name or a typed symbol and stream the latest quote. Research pulls headlines and the recent trend. Saving a mark still does not place an order.

## 2026-11-23 mid-day

### Discoveries / Notes
- v1.20.0 (`c49f8e0`) is LIVE on green `10.92.3.30`. Blue `10.92.3.29` is STANDBY on the same commit.
- Approved connections are Alpaca (paper or live), Coinbase, and Kraken. Keys are sealed with `BROKER_VAULT_KEY` on both web nodes. The value stays off git.
- Schwab, IBKR, and Tradier can be requested. Any unlisted broker is a review request and does not store a key.
- Release gate on green passed 115 tests plus `generated-release-broker-desk.spec.ts`.
- Paper window is unchanged. Contest code is still not loaded on CT100. Urgent feedback: 0.

### Decisions to Promote
- D-QS-029. Ready brokers store an encrypted user key. D-QS-028 still keeps community strategies off the house books.

### Blockers / Risks
- Replacing `BROKER_VAULT_KEY` does not reopen keys already saved.
- CT100 is still behind the contest commit. Do not start CT101.

## 2026-11-19 mid-day

### Discoveries / Notes
- Contest (`b327e88`) journals nine equity candidates and scores real closes in the current regime. Under 30 closes the book keeps today's choice. Shadows do not send orders. RL sizer and price-direction stay off.
- 2026-11-18 session: all four books heartbeating, zero opens and zero closes. Equity unrealized about -$92 on five names.
- CT100 disk move is a stop of the bot units, `pct move-disk`, then start on CT100. CT101 must stay stopped.
- Personal desk (`fcdc20c`, `6d9a23a`) is on green STANDBY. House mode or a personal paper set. Published notes can be marked on a personal paper book only. Unknown brokers get a paper slot. No credentials collected. Public site is still blue.
- Urgent feedback: 0.

### Decisions to Promote
- D-QS-028. Personal books are paper. Community strategies do not run on the house books.

### Blockers / Risks
- CT101 cannot take over if CT100 dies until an operator promotes Redis, pulls `57b3635`, and starts the four units.
- The contest does not run until the equity process on CT100 loads `b327e88`.

## 2026-11-18 mid-day

### Discoveries / Notes
- Equity on CT100 is `57b3635`, primary, 5 open paper positions. STANDBY is green `10.92.3.30`. LIVE stays blue on v1.19.2 (`09e0992`).
- Asset list is live again: 14,429 assets, 4,980 tradable, 100 large-cap names. TXSE no longer rejects the list.
- Washout plus volatility break will trade rarely. Coinbase and Kraken still have no fill on those setups since v1.18.6.
- Next product work is a candidate journal and regime scoring across the owned strategies. The regime model still names the old seven and does not pick a winner.
- Urgent feedback: 0.

### Decisions to Promote
- None recorded. Direction is the journal and the contest. Paper clock stays 2026-11-06. Live capital stays off.

### Blockers / Risks
- The two equity setups can stay flat for days. That is the gate, not a dead process.
- A start that never reaches the bar loop can still die at 90 seconds.

## 2026-11-18

### Discoveries / Notes
- D-QS-026. One process per book on CT100. CT101 bots stay stopped. The spare monitor logs stale heartbeats and does not promote Redis.
- `e675a1e` and `ab7c61e` are on main. Dashboard STANDBY is green `10.92.3.30`. LIVE stays green on v1.19.2 (`09e0992`).
- Equity and Coinbase were restarted onto `ab7c61e`. First start hit the 90-second watchdog; systemd restarted them. Equity is primary with 5 Alpaca paper positions. Coinbase paper completed a cycle with 0 orders.
- Kraken and Kraken Sprint stayed active from 22:53 UTC on `ab7c61e`. Both remain simulation. Do not flip `simulation_mode`.
- Urgent feedback: 0.

### Decisions to Promote
- D-QS-026 is in DECISIONS.md. It supersedes the promotion half of D-QS-022.

### Blockers / Risks
- Equity paper now runs the washout and the volatility break, long only. Open positions stay open. The paper clock stays on 2026-11-06. D-QS-027.
- A slow bot start can be killed at 90 seconds before the process notifies systemd.

## 2026-11-17

### Discoveries / Notes
- LIVE is green `10.92.3.30` CT138 on v1.19.2 (`09e0992`). STANDBY is blue `10.92.3.29` CT137, synced. HAProxy backend is green.
- Trading gate on green passed 48 tests plus the closed-bar spec before the bump. GitHub release v1.19.2 is cut.
- Equity on primary `10.92.3.27` uses the last finished daily bar. Standby equity on `10.92.3.28` stays stopped. Crypto and Kraken were not restarted for this release.
- Drawdown is the account-equity path. The old peak-profit formula had printed 288%.
- Paper window is still 2026-11-06 through about 2026-12-04. Do not restart the clock or loosen the 5% daily-loss limit.
- No urgent feedback items.

### Decisions to Promote
- None new. Daily-loss and quiet-hour gates stay as they are.

### Blockers / Risks
- Coinbase can stay quiet while the squeeze gate is unmet. That is the designed gate, not a stuck bot.

## 2026-11-11

### Discoveries / Notes
- LIVE is blue `10.92.3.29` on v1.19.1 (`473d88b`). STANDBY is green `10.92.3.30`, synced. Public site returned 200.
- qa-01 full gate passed, 112 tests, plus the bearer-login test. Bot release check passed.
- Day 4 of the window. On Monday, equity closed SPY at the target for +$4.54 and still held DIA, QQQ, and NVDA. Coinbase was flat at about $10,044.
- Kraken's Friday latch had been blocking every signal. After the fix it was short NEAR. Sprint was flat at $5,002.63.
- A restart had refilled Kraken cash from $5,000. Closed-trade results were restored. Kraken about +$3.39 after a −$1.01 NEAR round trip.
- No urgent feedback items.

### Decisions to Promote
- D-QS-025 is in DECISIONS.md. Do not loosen the 5% daily-loss limit.

### Blockers / Risks
- Equity's open NVDA loss was still the window's main red mark on Monday.
- Sprint still has too few closes to clear its estimated cost.

## Today

### Focus
- Mid-day checkpoint after shipping v1.18.8 and restarting the paper window.

### Discoveries / Notes
- LIVE is blue `10.92.3.29` on v1.18.8 (`e3d8c5d`). STANDBY is green `10.92.3.30` at `9c94dda`.
- A paper exit now closes the trade row. Performance scores closed trades for equity, Coinbase, and Kraken.
- The 2026-10-19 window was voided. The clock runs 2026-11-06 through about 2026-12-04.
- Kraken closed INJUSD for +$1.64 on the reset. Equity holds SPY and QQQ. Kraken is short NEAR and SUI. Coinbase is flat at $10,000.
- Standby trading gate passed 45 tests plus the closed-trade checks. Bot heartbeats were fresh. Regime was low-volatility range.
- No urgent feedback items.

### Decisions to Promote
- D-QS-023 is in DECISIONS.md. Do not start live capital or loosen the quiet-hour gates.

### Blockers / Risks
- The quiet-hour squeeze gate is unchanged, so the books can stay flat until a finished hour, a squeeze, and a pivot break.
- Kraken's displayed equity was about $4,738 against a $5,000 start after the reset. Not re-checked at mid-day.

### Links / Commands
- STANDBY: http://10.92.3.30:3001
- Next: `bash scripts/bot-release-check.sh`

## 2026-11-07

### Discoveries / Notes
- LIVE is green `10.92.3.30` on v1.19.0 (`8ff3e86`). STANDBY is blue `10.92.3.29`, synced. Docs commit `ef2b89b` is on main only.
- Day 2 of the window, about 7:06pm ET. All four heartbeats were fresh. Crypto books are flat.
- Coinbase closed UNI at the target, +$43.62. About +$38 after the 60 bp estimate.
- Kraken closed three band-snap shorts, +$4.40. About +$3 after the 40 bp estimate.
- Sprint closed ADA at the target and LINK at the stop, net +$2.63. About −$2 after the 40 bp estimate. Two trades.
- Equity closed two SPY trades for +$1.02 and still holds SPY, QQQ, NVDA, and DIA, open about −$150. Market closed until Monday.
- No urgent feedback items.

### Decisions to Promote
- D-QS-024 records the sprint book. Do not move that setup onto the other books.

### Blockers / Risks
- Sprint does not clear its estimated cost yet. Too few closes to judge.
- Equity's open loss is the window's main red mark until Monday.

## 2026-12-13

_Rolled from NOTES-TODAY.md_

---
date: 2026-12-12
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Score the 2026-11-06 paper window before any live capital

### Discoveries / Notes
- At 2026-12-12 12:40 UTC the four books were primary. Equity $111,613, five longs, about −$1,553 unrealized. Crypto $10,032. Kraken $5,002. Kraken Sprint $4,897.
- Crypto closed one trade on 2026-12-08 for about −$12. Equity has no close since the 2026-11-27 restart. The five longs are still DIA, IWM, MSFT, NVDA, and SPY.
- The calendar window ended about 2026-12-04. The clock stays 2026-11-06.

### Decisions to Promote
- None.

### Blockers / Risks
- Live capital stays off until the window is scored.
- ssh to prox2 (10.92.0.6) has no route from this Mac. qs-primary still answers.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'systemctl is-active quantshift-equity quantshift-crypto quantshift-kraken quantshift-kraken-sprint'` 

## 2026-12-14

_Rolled from NOTES-TODAY.md_

---
date: 2026-12-13
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Get the shadow book running on CT100. The dashboard is already on v1.22.0.

### Discoveries / Notes
- The quote-builder key is `CURSOR_API_KEY`. This account can run 57 model ids, including `composer-2.5` and `grok-4.7`. An unknown id is rejected.
- Shadow book default is `composer-2.5`, tools off, temp cwd. `SHADOW_MODEL_NAME` switches the id.
- Each name now carries `change_5`, `change_20`, `change_60`, and `range_pos` from the daily bars. Equity still decides once a day. Crypto still decides on the 15-minute bar.
- v1.22.0 (`3cf388f`) is LIVE on blue and STANDBY on green. Trading gate 48/48 plus the shadow-book check passed. Composer stays the trial model. Grok 4.7 is the fallback after there is a journal to score (D-QS-033).
- Three crypto books on every 15-minute bar is about 2,000 agent runs a week on the same key as the quote builder.
- Playwright reports under `apps/web/` were still tracked and blocked the qa-01 gate. They are gitignored now.

### Decisions to Promote
- D-QS-033 recorded: try `composer-2.5`, switch to `grok-4.7` only if the journal or the weekly pool is weak.

### Blockers / Risks
- [2026-12-14] The key is on CT100 in `/etc/quantshift/shadow.env` (mode 600). `cursor-sdk==1.6.0` is in the venv. Kraken main journaled `composer-2.5`.
- Equity and Coinbase need a 10-minute watchdog. FinBERT loads longer than 90 seconds, and the first heartbeat is after that load.
- Coinbase `generate_signals` threw `IndexError` in `predict_regime` (`index 3` on a 3-class model) and the executor returned before the shadow sheet. Fixed in `01f8c25`. Coinbase then journaled `composer-2.5`.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'`

## 2026-12-18

_Rolled from NOTES-TODAY.md_

---
date: 2026-12-14
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Paper window starts 2026-12-15. v1.22.2 is LIVE on blue.

### Discoveries / Notes
- Kraken, sprint, and Coinbase wrote `composer-2.5` shadow rows. The key is in `/etc/quantshift/shadow.env`. `cursor-sdk==1.6.0` is installed. CT100 is on `126c5d5`.
- Coinbase threw in `predict_regime` because a class label was used as a probability index. Fixed in `01f8c25`.
- Equity and Coinbase need a 10-minute watchdog. FinBERT loads longer than 90 seconds.
- Two standby deploys updated green only. LIVE stayed blue. The release path is `/ship`, then `/sync`.
- Governance submodule is `7bd0a25` (`0a57e3c`). No promotions. That commit was not deployed.
- v1.22.1 shipped. LIVE is green. STANDBY is blue, both at `20eb244` before the close commit.
- The five Monday opening sells expired unfilled. Market sells closed NVDA, MSFT, DIA, SPY, and IWM. Journal rows are closed and stay outside the new window.
- My book Close sells only the held size during an open session (`c5cc9ba`, D-QS-034). Equity bot on CT100 restarted at the same commit and retries an expired opening sell.
- v1.22.2 shipped. Full suite 119/119 plus the Close test passed on blue. Traffic is blue. Green sync follows.

### Decisions to Promote
- D-QS-034 recorded: personal Close is reduce-only; house books stay automated.

### Blockers / Risks
- Equity has not journaled a new-window trade. It waits for a finished daily bar. The Monday sells are outside the scored window.
- My book Close is not on LIVE until `/ship`.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'` 

## 2026-12-20

_Rolled from NOTES-TODAY.md_

---
date: 2026-12-18
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Paper window opened 2026-12-18. Score expectancy after costs. Win rate is diagnostic.

### Discoveries / Notes
- v1.22.2 is LIVE on blue. Green is STANDBY on the same version. CT100 is on `c5cc9ba`.
- On 2026-12-16 and 2026-12-17 the equity, Coinbase, Kraken, and sprint services were active with fresh heartbeats.
- On 2026-12-17 the house trades table had no open row and no trade touched since Dec 15. The gate is 0 closes toward 10.
- Shadow crypto books were down $229 on $20,000 at 3:33pm ET on Dec 17. Kraken had traded 287 of 324 bars and was down $107.
- Equity's shadow book sold TTWO on the Dec 16 daily bar and was still long META, GE, and AVGO. That mark was $964 under the Dec 15 entry snapshot.
- Lifetime closed paper P&L in the trades table was -$1,653. Those closes are older than this window.
- v1.23.0 (`34596a5`) is on STANDBY green. Trading tests 51/51 passed. LIVE is still blue on v1.22.2.
- CT100 is on `34596a5`. Equity, Coinbase, Kraken, and sprint are active with fresh heartbeats.
- D-QS-035 records the expectancy gate and the 2026-12-18 paper clock.
- `journalctl` on CT100 hung after the bot restart. Heartbeats and regime rows were used instead.
- Costs are deducted in the Evaluation score and still not taken from paper cash.

### Decisions to Promote
- D-QS-035 is recorded. The shadow book was not retuned.

### Blockers / Risks
- The new window has no scored close yet. Do not count the five Monday equity closes.
- Kraken's shadow book changes names on almost every 15-minute bar. That pace is the thing to watch. Do not retune from this sample.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'`

## 2026-12-22

_Rolled from NOTES-TODAY.md_

---
date: 2026-12-20
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- Paper window opened 2026-12-18. Score house expectancy after costs. Watch the slower AI house book on STANDBY.

### Discoveries / Notes
- LIVE is blue on `14cbd9c` (v1.24.0). STANDBY is green on `ab4183a`. CT100 is on `ab4183a`.
- D-QS-036 records the AI house book. D-QS-037 records the slower crypto rails and the after-close equity decision.
- Equity AI judged Friday's bar `2026-12-18` at 12:25 UTC after the close. Coinbase quiet hour: 15/15 names had no squeeze, no washout, and no band snap.
- CT100 logrotate is installed. Leftover logs compressed from 3.7G to 241M.
- Playwright against STANDBY HTTPS passed for the quiet-hour diagnostics.
- `journalctl` on CT100 still hangs. Use heartbeats instead.

### Decisions to Promote
- D-QS-036 is recorded.
- D-QS-037 is recorded.

### Blockers / Risks
- The house window still needs scored closes. Do not count AI closes toward the house gate.
- Do not start live capital. `/release` only when asked.

### Links / Commands
- `ssh -o BatchMode=yes -o ConnectTimeout=12 qs-primary 'echo up'`
- STANDBY: `https://green.quantshift.io`

## 2026-12-24

_Rolled from NOTES-TODAY.md_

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

## 2026-12-25

_Rolled from NOTES-TODAY.md_

---
date: 2026-12-24
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- v2.2.0 is LIVE. Stay simulation-only. QS-09 stays out of scope.

### Discoveries / Notes
- 2026-12-24: `/ship` and `/sync` released v2.2.0 from `main` `5b8535d`. qa-01 Labs gate 46/46 plus 3 generated tests. LIVE BLUE CT209. STANDBY GREEN CT210. Apex `/api/version` is `quantshift-v2` 2.2.0 simulation. Live path stays disabled.
- 2026-12-24: QS-03B Labs restoration shipped. Event 5 shows cash $9,497 + holdings $500 = equity $9,997, net −$3. Pytest 85. Private mockups stay outside the repo.
- 2026-12-24: Cory authorized the QS-03B build after approving the revised sequence. `/ship` and `/sync` followed.
- 2026-12-24: `/ship` and `/sync` released v2.1.0 from `main` `4bf5673`. qa-01 full suite 38/38 plus 6 generated tests. LIVE GREEN CT210. STANDBY BLUE CT209. Apex `/api/version` is `quantshift-v2` 2.1.0 simulation. Live path stays disabled.
- 2026-12-24: QS-08 Operations deployed to STANDBY GREEN CT210 at `f945850`. Pytest 82. STANDBY Playwright 38/38. Chrome showed https://green.quantshift.io/ops. LIVE stays BLUE CT209. Live path stays disabled.
- 2026-12-24: PLAN.md is now the v2 rebuild handoff (D-QS-048). The old v1 production roadmap is archived. QS-08 is on STANDBY.
- 2026-12-24: QS-07 Command deployed to STANDBY GREEN CT210 at `c7010db`. Pytest 74 passed. Labs Playwright 29/29 on https://green.quantshift.io. LIVE stays BLUE CT209. Chrome showed mandate grant, arbitration, interventions, request 472, Labs Reset to $10000.00, and candidate 184 still blocked.
- 2026-12-24: Checkpoint `29e02f5` is the current STANDBY hash. Chrome confirmed https://green.quantshift.io/ops. LIVE was not switched.
- 2026-12-24: `/ship` and `/sync` released v2.0.0 from `main` `3b3ffdb`. LIVE BLUE CT209. STANDBY GREEN CT210. Apex `/api/version` is `quantshift-v2` 2.0.0 simulation.
- 2026-12-24: qa-01 Labs gate passed 18/18 plus 4 generated tests on STANDBY before the bump.
- 2026-12-24: MCP and Cloudy-Work now pull `main` into `/opt/quantshift/v2/apps/web`. Parked v1 stays on `archive/v1` and `v1-final`.
- 2026-12-24: D-QS-046 records that `/ship` and `/sync` release v2 Labs. Full v1 offboarding waits until v2 is confirmed.

### Decisions to Promote
- Promoted: D-QS-050. QS-03B combined Labs restoration shipped in v2.2.0.
- Promoted: D-QS-049. QS-08 operations stay scripted and simulation-only.
- Promoted: D-QS-048. The v2 rebuild handoff is the plan of record.
- Promoted: D-QS-047. QS-07 Command stays scripted and simulation-only.
- Promoted: D-QS-046. QuantShift ship and sync release v2 Labs.

### Blockers / Risks
- Do not start live capital.
- Do not deploy parked v1 onto CT209/CT210.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/labs`
- STANDBY: `https://green.quantshift.io/labs`
- Release: `https://github.com/heybearc/quantshift/releases/tag/v2.2.0`

## 2026-12-26

_Rolled from NOTES-TODAY.md_

---
date: 2026-12-25
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- v2.7.0 is LIVE on GREEN CT210. BLUE CT209 is STANDBY on the same release. Stay simulation-only. QS-09 stays out of scope.

### Discoveries / Notes
- 2026-12-25: `/ship` and `/sync` released v2.5.0. qa-01 Labs gate 58/58 plus 6 generated tests. LIVE GREEN CT210 `fe9e4e4`. Apex `/api/version` is 2.5.0 simulation.
- 2026-12-25: R3 read-only gap assessment delivered. LIVE BLUE CT209 and STANDBY GREEN CT210 remain v2.2.0 `5b8535d`. Local `main` is `2c5b463`.
- 2026-12-25: `QuantShift-Motion.html` inspected in place. Coinbase replay and Six-role demo confirmed. Distinctive interaction is role-click seek plus gold spark to stage. Prototype not copied.
- 2026-12-25: v2.2.0 Labs still uses continuous atom spin, static role labels, 350 ms replay, and no Engine Performance panel. Replay and demo bundle are not autonomous execution.
- 2026-12-25: QS-04B building blocks remain scripted. No live feed, paid Arena, or 100-symbol scanner. Mac 5.57 / 6.26 ms baseline was not re-measured.
- 2026-12-25: Coinbase public REST needs a User-Agent. Incomplete candles after capture time are dropped so the tape has no lookahead.
- 2026-12-25: `/ship` and `/sync` released v2.3.0. LIVE GREEN CT210 and STANDBY BLUE CT209 are `cdd5c59`. qa-01 Labs gate 49/49 plus 3 generated tests. Apex `/api/version` is 2.3.0 simulation.
- 2026-12-25: Labs default run is recorded Coinbase paper. BTC hold fills 0.0100 BTC on a later recorded quote. Constructed TEST-USD fixtures stay labeled.
- 2026-12-25: Live Coinbase public paper feed is on STANDBY BLUE CT209 `83b46db`. Default run is `live`. Pytest 93. qa-01 Labs 52/52. LIVE remains GREEN CT210 v2.3.0.
- 2026-12-25: Live books poll 8 USD pairs with no API key. BTC hold fills 0.0100 BTC on a later live quote. Books advance on Labs or `/api/labs/live` requests and pause if nothing is polling.
- 2026-12-25: `/ship` and `/sync` released v2.4.0. qa-01 Labs gate 52/52 plus 3 generated tests. LIVE BLUE CT209 `8d4c398`. Apex `/api/version` is 2.4.0 simulation.
- 2026-12-25: v1 paper CDP key installed on CT209 and CT210 as a host secret. Labs still uses the public feed. Broker remains false. Key not committed.
- 2026-12-25: QS-03C deployed to STANDBY GREEN CT210 `d308bdb`. Pytest 96. STANDBY Playwright 11/11. GREEN 2,000-run baseline median 0.218 ms, p95 0.395 ms.
- 2026-12-25: QS-03C shipped in v2.5.0 after `/ship` and `/sync`.
- 2026-12-25: `/checkpoint` recorded LIVE GREEN CT210 `fe9e4e4` and STANDBY BLUE CT209 on v2.5.0.
- 2026-12-25: Discovery paper book is on STANDBY BLUE CT209 `72868e5`. Pytest 104. qa-01 Labs 60/60. LIVE remains GREEN CT210 v2.5.0. The recorded tape stayed in cash because no name beat fees and spread.
- 2026-12-25: `/ship` and `/sync` released v2.6.0. qa-01 Labs gate 63/63 plus 5 generated tests. LIVE BLUE CT209 `e866e74`. Apex `/api/version` is 2.6.0 simulation.
- 2026-12-25: `/checkpoint` recorded LIVE BLUE CT209 `e866e74` v2.6.0 and STANDBY GREEN CT210 `088239a`.
- 2026-12-25: Scaled live Coinbase feed is on STANDBY GREEN CT210 `d040a66`. Pytest 111. qa-01 Labs 65/65. LIVE remains BLUE CT209 v2.6.0. STANDBY polled 100 USD pairs. Discovery stayed in cash at $10,000.00. Recorded tape remains 8 pairs.
- 2026-12-25: Live payload and discovery accounting fixes are on STANDBY GREEN CT210 `d6a3b06`. Pytest 116. qa-01 Labs 66/66. LIVE remains BLUE CT209 v2.6.0. LIVE `/api/labs/live` is 503. STANDBY discovery window restarted after the zero-entry book was archived.
- 2026-12-25: `/checkpoint` recorded LIVE BLUE CT209 `e866e74` v2.6.0 and STANDBY GREEN CT210 `20869aa`. STANDBY live API is 200 with 100 pairs. LIVE `/api/labs/live` remains 503 until `/ship`.
- 2026-12-25: `/ship` and `/sync` released v2.7.0. qa-01 Labs gate 68/68 plus 8 generated tests. LIVE GREEN CT210 `2ca7e24`. Apex `/api/version` is 2.7.0 simulation. Apex `/api/labs/live` is 200 with 100 pairs.

### Decisions to Promote
- Promoted: D-QS-051. R3 planning only; QS-03C and QS-04B stay unauthorized.
- Promoted: D-QS-052. R3 owner answers authorize QS-03C and QS-04B.
- Promoted: D-QS-053. v2.3.0 Labs opens on a recorded Coinbase public tape.
- Promoted: D-QS-054. STANDBY Labs opens on a live Coinbase public paper feed.
- Promoted: D-QS-055. v1 paper Coinbase CDP key is a container secret.
- Promoted: D-QS-056. QS-03C customer experience is on STANDBY.
- Promoted: D-QS-057. v2.4.0 Labs opens on a live Coinbase public paper feed.
- Promoted: D-QS-058. v2.5.0 ships QS-03C Labs roles, replay controls, and engine timings.
- Promoted: D-QS-059. STANDBY Labs screens live Coinbase quotes in a discovery paper book.
- Promoted: D-QS-060. v2.6.0 ships the discovery paper book.
- Promoted: D-QS-061. STANDBY Labs scales the live Coinbase paper feed toward 100 USD pairs.
- Promoted: D-QS-062. STANDBY Labs keeps the live paper payload readable and discovery entries precise.
- Promoted: D-QS-063. v2.7.0 ships the 100-pair live feed and discovery accounting fixes.

### Blockers / Risks
- v2.7.0 is LIVE on GREEN CT210. BLUE CT209 is STANDBY on the same release.
- Live paper books pause if Labs and `/api/labs/live` are idle.
- Do not start paid Arena until keys and a spend cap exist.
- Do not start live capital.
- Do not deploy parked v1 onto CT209/CT210.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/labs` (GREEN CT210, v2.7.0 `2ca7e24`)
- STANDBY: `https://blue.quantshift.io/labs?run=live` (BLUE CT209, `2ca7e24`)
- Release: `https://github.com/heybearc/quantshift/releases/tag/v2.7.0`
- Private motion prototype: `/Users/cory/Documents/ChatGPT/Chief Architect/QuantShift-Motion.html`

## 2026-12-27

_Rolled from NOTES-TODAY.md_

---
date: 2026-12-26
purpose: Scratchpad for today's discoveries (promote on /checkpoint)
---

## Today

### Focus
- v2.8.0 shipped R2 operating workspace (D-QS-065). LIVE is BLUE CT209. Broker, paper orders, and QS-09 stay off.

### Discoveries / Notes
- 2026-12-26: R2 package SHA256 `9f03e3d4bcaad9cd470030550b05790d38f3f2646fa2ac3296cb8323d0f433bc` confirmed. Local implementation started on `main` `ac8fee1`. Changes stay uncommitted and undeployed.
- 2026-12-26: R2 local kernel and signed-in UI are in the working tree. Pytest 131. Local Next build. Journey walk on `127.0.0.1:3014`. Designer critic ran; qa-01 captures unverified.
- 2026-12-26: Local worker holds the Labs lease. External gates remain off: broker, paper orders, pilot, paid services, customer access, real capital, QS-09.
- 2026-12-26: `/checkpoint` recorded LIVE GREEN CT210 `2ca7e24` v2.7.0 and STANDBY BLUE CT209 `84672de`. Both `/api/version` endpoints report 2.7.0 simulation.
- 2026-12-26: `/ship` and `/sync` released v2.8.0. qa-01 Labs gate 76/76 plus 33 generated tests. Apex `/api/version` is 2.8.0. LIVE BLUE CT209.
- 2026-12-25: `/ship` and `/sync` released v2.7.0. qa-01 Labs gate 68/68 plus 8 generated tests. Apex `/api/labs/live` is 200 with 100 pairs.
- Live BTC generated test waits for the live fill and pair count before asserting the ledger.
- 2026-12-26: `/checkpoint` recorded LIVE BLUE CT209 `d5ff496` v2.8.0 and STANDBY GREEN CT210 `1dff082`. Both `/api/version` endpoints report 2.8.0 simulation.
- 2026-12-26: First STANDBY health check after R2 failed because the Labs worker started with Next. Start now waits for `/api/version` before the worker.
- 2026-12-26: Operating isolation returned 503 until access-denial stdout was parsed. Missing workspace now returns 403.
- 2026-12-26: GREEN sync health check failed once, then passed on retry. Worker is running on both colors.

### Decisions to Promote
- Promoted: D-QS-065. v2.8.0 ships the R2 operating workspace with gates still off.
- Promoted: D-QS-064. R2 full application and broker paper readiness build is authorized locally.
- Promoted: D-QS-063. v2.7.0 ships the 100-pair live feed and discovery accounting fixes.

### Blockers / Risks
- R2 `GET /api/labs/live` is read-only. The local worker must keep running or Labs shows the last snapshot.
- Live paper books pause if Labs and `/api/labs/live` are idle.
- Do not start paid Arena until keys and a spend cap exist.
- Do not start live capital.
- Do not deploy parked v1 onto CT209/CT210.
- TypeScript stays on 6.0.3 because `eslint-config-next` 16.5.3 peers `typescript <6.1.0`.
- Domain is in the post-transfer lock (`clientTransferProhibited`, `transferPeriod`).
- Do not run the Level B archive script; it archives the whole GitHub repo.

### Links / Commands
- LIVE: `https://quantshift.io/` (BLUE CT209, v2.8.0 `d5ff496`)
- STANDBY: `https://green.quantshift.io/` (GREEN CT210, `1dff082`)
- Release: `https://github.com/heybearc/quantshift/releases/tag/v2.8.0`
- Private motion prototype: `/Users/cory/Documents/ChatGPT/Chief Architect/QuantShift-Motion.html`

# QuantShift Repo-Local Decisions

This file tracks decisions specific to working on the QuantShift repo.

For shared architectural decisions that apply to all apps, see `.cloudy-work/_cloudy-ops/context/DECISIONS.md`.

---

## D-QS-067: R3.1 read-only paper candidate is authorized on STANDBY only
- **Decision:** Cory authorized integrating QuantShift R3.1 `7b9d55e` onto verified STANDBY only. No `/ship`, `/sync`, traffic change, broker connection, credentials, paper sync, orders, pilot, paid services, customer access, real capital, or QS-09.
- **Why:** Codex handoff dated 27 December 2026. Session issuance and independent ledger projection remain pending. No activation.
- **When:** 2026-12-27
- **Do not:** Switch LIVE, connect a broker, submit orders, or treat hosted QA as activation.

## D-QS-066: v2.9.0 ships the Labs Terminal and live-feed recovery
- **Decision:** `/ship` and `/sync` released v2.9.0. LIVE is GREEN CT210 `b086826`. Labs opens as a Terminal. Live discovery no longer retries impossible sells. Broker, paper orders, unattended pilot, paid services, customer access, and real capital stay off. QS-09 stays out of scope.
- **Why:** The Labs gate passed on STANDBY and Cory asked to `/ship` and `/sync`.
- **When:** 2026-12-26
- **Do not:** Treat this ship as broker proof, paper-order authority, customer access, or live capital.

## D-QS-065: v2.8.0 ships the R2 operating workspace with gates still off
- **Decision:** `/ship` and `/sync` released v2.8.0. LIVE is BLUE CT209. Overview, Journal, Onboarding, Labs, Governance, Command Paper, and Operations read tenant operating records. Broker connect, paper orders, unattended pilot, paid services, customer access, and real capital stay off. QS-09 stays out of scope.
- **Why:** The Labs gate passed on STANDBY and Cory asked to deploy R2, then `/ship` and `/sync`.
- **When:** 2026-12-26
- **Do not:** Treat this ship as broker proof, paper-order authority, customer access, or live capital. Do not start paid Arena. Do not start QS-09.

## D-QS-064: R2 full application and broker paper readiness build is authorized locally
- **Decision:** Cory Allen authorized building QuantShift Full Application and Broker Paper Readiness R2 on 26 December 2026. This overrides the planning-only and no-build language in QuantShift-Handoff-R2.md. Scope covers stages 0, 1A, 1B, 2, 3 and 4, including later feature expansion and beta-readiness engineering. Package SHA256 `9f03e3d4bcaad9cd470030550b05790d38f3f2646fa2ac3296cb8323d0f433bc` supersedes QuantShift-Paper.zip. Baseline is `main` `ac8fee1`. Labs stays broker-free (D-QS-054, D-QS-055, D-QS-063). Command Paper uses a separate paper-only adapter. External activation stays gated off: no deploy, ship/sync, broker account connection, credential use for trading, paper orders, unattended pilot, paid services, customer access, real-money trading or QS-09. Changes stay local.
- **Why:** Owner build authorization dated 26 December 2026. The R2 document itself remained review-only until this separate approval.
- **When:** 2026-12-26
- **Do not:** Push, deploy, connect a broker, submit paper or live orders, activate an unattended pilot, open customer access, start paid Arena, or treat offline tests as broker proof. Do not flip a Labs flag to enable trading. Do not carry simulated balances, sample candidate 184, or demo fills onto operating paths.

## D-QS-063: v2.7.0 ships the 100-pair live feed and discovery accounting fixes
- **Decision:** `/ship` and `/sync` released v2.7.0. LIVE Labs polls up to 100 liquid Coinbase USD pairs. Discovery waits for a pending buy and keeps sub-cent entries. LIVE is GREEN CT210. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** The Labs gate passed on STANDBY and Cory asked to `/ship` and `/sync`.
- **When:** 2026-12-25
- **Do not:** Treat a wider universe or a discovery fill as authority. Do not start paid Arena. Do not place orders. Do not start live capital.

## D-QS-062: STANDBY Labs keeps the live paper payload readable and discovery entries precise
- **Decision:** Labs on STANDBY reads live paper stdout with an 8 MB buffer, trims discovery decisions older than two hours unless they filled, fills pending discovery orders before the next screen, keeps sub-cent entry prices, and restarts a discovery book whose entry rounded to zero. Ranking cannot promote. No paid calls. No broker. LIVE remains v2.6.0 until `/ship`. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** The 100-pair live payload and unbounded discovery decisions crossed Node's 1 MB stdout default. LIVE `/api/labs/live` returned 503. The wider universe also bought a sub-cent name twice and stored entry 0.00.
- **When:** 2026-12-25
- **Do not:** Treat a discovery fill as authority. Do not start paid Arena. Do not place orders. Do not switch LIVE without `/ship`.

## D-QS-061: STANDBY Labs scales the live Coinbase paper feed toward 100 USD pairs
- **Decision:** Labs on STANDBY ranks the public Coinbase USD spot universe by 24h quote volume, drops stablecoin bases, and polls up to 100 liquid pairs including BTC-USD. Recorded tape stays on the original 8 pairs. Missing books are skipped; a missing BTC book fails closed. The 90-day / 100-close window restarts for this universe. Ranking cannot promote. No paid calls. No broker. LIVE remains v2.6.0 until `/ship`. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** D-QS-052 authorized scaling toward 100 after container timings. STANDBY ranked the universe in about 1s and polled 100 tickers in about 2.4s with four workers.
- **When:** 2026-12-25
- **Do not:** Treat a wider universe as authority. Do not start paid Arena. Do not place orders. Do not switch LIVE without `/ship`.

## D-QS-060: v2.6.0 ships the discovery paper book
- **Decision:** `/ship` and `/sync` released v2.6.0. Labs can open live and recorded discovery paper books on Coinbase public quotes. The screen buys only when a mid-price move beats fees and spread. LIVE is BLUE CT209. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** The Labs gate passed on STANDBY and Cory asked to `/ship` and `/sync`.
- **When:** 2026-12-25
- **Do not:** Treat a discovery fill as authority. Do not start paid Arena. Do not place orders. Do not start live capital.

## D-QS-059: STANDBY Labs screens live Coinbase quotes in a discovery paper book
- **Decision:** Labs on STANDBY adds a deterministic discovery book on the live Coinbase public feed and the recorded tape. The screen buys only when a mid-price move beats round-trip fees and spread, otherwise it holds or records no opportunity. Stale quotes fail closed. Raw quotes are kept for 90 days. The forward window requires 90 days and 100 closes; ranking cannot promote. No paid calls. No broker. LIVE remains v2.5.0 until `/ship`. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** Cash and BTC hold books showed live quotes. The next slice tests those quotes with a paper discovery book.
- **When:** 2026-12-25
- **Do not:** Treat a discovery fill as authority. Do not start paid Arena. Do not place orders. Do not switch LIVE without `/ship`.

## D-QS-058: v2.5.0 ships QS-03C Labs roles, replay controls, and engine timings
- **Decision:** `/ship` and `/sync` released v2.5.0. Labs role buttons seek the latest recorded event for that role at the current cursor. Replay has speed, keyboard seek, and reduced motion. Engine Performance shows labeled 2,000-run container timings. LIVE is GREEN CT210. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** The QS-03C Labs gate passed on STANDBY and Cory asked to `/ship` and `/sync`.
- **When:** 2026-12-25
- **Do not:** Treat engine timings as a trading result. Do not start live capital. Do not copy `QuantShift-Motion.html` into the repo.

## D-QS-057: v2.4.0 Labs opens on a live Coinbase public paper feed
- **Decision:** `/ship` and `/sync` released v2.4.0. Labs defaults to a live Coinbase Exchange public ticker feed for 8 USD pairs, including BTC-USD. Cash and BTC hold paper books stay simulation only. Recorded tape and constructed TEST-USD fixtures stay available and labeled. LIVE is BLUE CT209. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** The live public feed passed the qa-01 Labs gate on STANDBY and Cory asked to ship it.
- **When:** 2026-12-25
- **Do not:** Treat this as a broker or live-capital path. Do not place orders. Do not start paid Arena.

## D-QS-056: QS-03C customer experience is on STANDBY
- **Decision:** QS-03C adds event-linked roles, one-shot motion, playback speed, keyboard seek, reduced motion, and an Engine Performance panel under Session trace. The six-role illustration stays out of Labs. The private motion prototype stays outside the repo. Cory remains visual sign-off owner. QS-03C stays on STANDBY until a later `/ship`. Live capital stays 0.00.
- **Why:** D-QS-052 authorized the customer-experience slice after the live public feed shipped as v2.4.0.
- **When:** 2026-12-25
- **Do not:** Copy `QuantShift-Motion.html` into the repo. Do not ship QS-03C without visual sign-off. Do not start live capital.

## D-QS-055: v1 paper Coinbase CDP key is a container secret
- **Decision:** The v1 dry-run Coinbase CDP key pair is installed on CT209 and CT210 as a host secret. Labs still uses the public ticker feed. The key does not place orders, does not enable a broker, and does not start live capital. `/api/labs/live` stays `broker: false` and `realCapital: false`.
- **Why:** Cory asked to recover the v1 paper-trading key onto both v2 colors after the v2.4.0 sync.
- **When:** 2026-12-25
- **Do not:** Commit the key. Do not print the key. Do not place orders. Do not start CT100 or CT101.

## D-QS-054: STANDBY Labs opens on a live Coinbase public paper feed
- **Decision:** Labs on STANDBY defaults to a live Coinbase Exchange public ticker feed for 8 USD pairs, including BTC-USD. Cash and BTC hold paper books advance on each Labs or `/api/labs/live` request, then every 10 seconds while a live run is open. No API key. No broker. Recorded tape and constructed TEST-USD fixtures stay available and labeled. LIVE remains v2.3.0 until `/ship`. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** Cory asked to build the next slice toward a live paper lab that tests real-world information. The recorded tape was offline replay. This slice is the separately gated read-only public feed.
- **When:** 2026-12-25
- **Do not:** Treat this as a broker or live-capital path. Do not place orders. Do not start paid Arena. Do not switch LIVE without `/ship`.

## D-QS-053: v2.3.0 Labs opens on a recorded Coinbase public tape
- **Decision:** `/ship` and `/sync` released v2.3.0. Labs defaults to an offline replay of recorded Coinbase Exchange public quotes. Paper books are a $10,000 cash book and a BTC hold that fills 0.0100 BTC on a later recorded quote. Constructed TEST-USD fixtures stay available and labeled. This is not a live feed, not a broker, and not paid Arena. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** Cory said the destination is a live paper lab that tests real-world information, and that “scripted” meant invented. The first slice records public quotes and replays them. A streaming feed stays a later gate.
- **When:** 2026-12-25
- **Do not:** Treat the recorded tape as a live market feed. Do not place orders. Do not start live capital. Do not call paid models from this release.

## D-QS-052: R3 owner answers authorize QS-03C and QS-04B
- **Decision:** Cory authorized both QS-03C and QS-04B. The six-role illustration stays out of Labs; the private motion prototype is reference only. Engine Performance belongs on Terminal under Session trace. Re-measure the 2,000-run baseline on the containers after deploy. Feed default is offline recorded data first, then Coinbase public market data with no trading keys, first cap 8 liquid USD pairs including BTC-USD, journals kept, raw quotes kept for the active 90-day window plus replay, scale toward 100 only after container timings. Arena may later use Grok, OpenAI, and OpenRouter keys as container secrets; Gemini and Claude go through OpenRouter and stay labeled as OpenRouter-routed. Approve 90 days and 100 closes; restart the clock when improvements ship; earlier windows remain evidence for the version that produced them; ranking cannot promote. Ship QS-03C and QS-04B together when those slices are ready. Cory remains visual sign-off owner.
- **Why:** R3 planning asked for owner decisions before build. The answers lift the D-QS-051 hold for those two scopes.
- **When:** 2026-12-25
- **Do not:** Copy the private prototype into the repo. Do not put keys in git. Do not start paid calls before keys and a spend cap. Do not start live capital. QS-09 stays out of scope.

## D-QS-051: R3 planning only; QS-03C and QS-04B stay unauthorized
- **Status:** Superseded by D-QS-052.
- **Decision:** Chief Architect handoff R3 is received. QS-03C customer experience and QS-04B autonomous discovery plus forward simulation are proposed only. Cory authorized read-only planning. Hold remains until a later explicit authorization for each next action. Private motion prototype and R2 images stay outside the repo. Live capital stays 0.00. QS-09 stays out of scope.
- **Why:** v2.2.0 replay and the demo bundle do not demonstrate autonomous execution. Visual motion, Engine Performance, recorded-data discovery, and a gated read-only feed need owner decisions before any build or pilot.
- **When:** 2026-12-25
- **Do not:** Implement, deploy, call models, spend, open a feed, start a pilot, or copy private prototypes into the repo from this planning pass. Do not treat scripted Arena or 350 ms replay as forward evidence.

## D-QS-050: QS-03B combined Labs restoration shipped in v2.2.0
- **Decision:** QS-03B restores the Labs terminal as one product: A default Terminal, B Journal/Ledger, and C Observation. Shared identity, deterministic ledger, selected run, and synchronized replay cursor. Event 5 must show cash $9,497 + holdings $500 = equity $9,997, net −$3. Image timestamps, labels, charts, and agent states are illustrative. Event records govern values. Cory authorized the build, then `/ship` and `/sync` released v2.2.0. Live capital stays 0.00.
- **Why:** QS-03 passed smoke checks and missed T13–T14 visual acceptance. Cash-only Net showed −$503 at the Coinbase fill.
- **When:** 2026-12-24
- **Do not:** Copy private mockups or prototype sample results into the repo. Do not invent workers or market data. Do not start live capital.

## D-QS-049: QS-08 operations stays scripted and simulation-only
- **Decision:** QS-08 records security boundaries, restore drills, reliability, v2 rollout targets, and a retirement rehearsal. Runtime identities fail closed. A web rollback cannot rewrite the ledger. Live capital stays 0.00. Passing CI cannot authorize capital. Deploy targets stay CT209/CT210.
- **Why:** Operational readiness has to prove restore, isolation, and retirement without opening a live path.
- **When:** 2026-12-24
- **Do not:** Start live capital. Do not start CT101. Do not deploy parked v1 onto CT209/CT210. Do not delete v1 containers or shared services.

## D-QS-048: The v2 rebuild handoff is the plan of record
- **Decision:** `PLAN.md` is the QuantShift v2 rebuild handoff. It supersedes the v1 production roadmap, the old paper-window gate, and earlier planned items that assumed v1 continuity. The archived v1 roadmap is `docs/archive/PLAN-v1-production-roadmap-2026-12-24.md`. Handoff text lives in `v2/docs/handoff/`.
- **Why:** The owner moved the rebuild handoff into the plan and made it supersede previous planned items.
- **When:** 2026-12-24
- **Do not:** Restore v1 paper-window, live-capital, or Phase 0–8 items as current work. Do not start QS-09 without a separate owner decision.

## D-QS-047: QS-07 Command stays scripted and simulation-only
- **Decision:** QS-07 runs Command in shadow, then paper. Mandates default deny, bind to exact approved versions, and keep max live capital at 0.00. Arbitration nets correlated exposure and opposite orders. Independent risk veto overrides the allocator. Request 472 can open Labs research and cannot replace Command policy. Candidate 184 stays blocked while validation is pending.
- **Why:** Command has to operate inside owner mandates without treating a research result as authority.
- **When:** 2026-12-24
- **Do not:** Start live capital. Do not let Labs promote or rewrite an operating strategy. Do not deploy parked v1 onto CT209/CT210.

## D-QS-046: QuantShift ship and sync release v2 Labs
- **Decision:** `/ship` and `/sync` release QuantShift v2 Labs on CT209/CT210. The site root is `v2/apps/web`. The release gate is `scripts/release-test.sh gate|labs`. Parked v1 stays recoverable on `archive/v1`, tag `v1-final`, powered-off CT100/101/137/138, and the recovery folder. Full v1 offboarding waits until v2 is confirmed.
- **Why:** v1 is retired from LIVE. The release pipeline still described the parked dashboard until this change.
- **When:** 2026-12-24
- **Do not:** Deploy parked v1 onto CT209/CT210. Do not start live capital. Do not delete v1 containers or the old database in this release.

## D-QS-045: QS-06 governance stays scripted and simulation-only
- **Decision:** QS-06 keeps an immutable component registry, candidate 184 report, version diff, independent validation, scoped approval, champion/challenger comparison, and rollback. Attractive sample metrics cannot grant shadow, paper, live, or Command access. Approvals bind to the exact artifact. A suspended champion pauses new exposure and cannot be replaced by a silent challenger.
- **Why:** Eligibility is distinct from activation. A research actor cannot validate or approve its own work.
- **When:** 2026-12-23
- **Do not:** Enable live capital, treat a challenger lead as suitability, or deploy this slice from the v2 worktree while `.no-auto-deploy` is set.

## D-QS-044: QS-05 experiment slate stays scripted and simulation-only
- **Decision:** QS-05 runs six equal-start $10,000 Coinbase books, a separate $120 Moonshot, and scripted Arena adapters. Market ingestion is read-only fixture data. The prospective pilot freezes the protocol before enrollment and keeps the holdout closed. Ranking cannot confer Command authority.
- **Why:** The first experiment slate has to keep ledgers, protocols, and provider costs separate.
- **When:** 2026-12-23
- **Do not:** Call a paid provider, mix Moonshot into the $10,000 rank, restart a Moonshot session, or treat a Classic comparison as proof of adaptation.

## D-QS-043: v2 Labs runs current stable Next.js, React, and Tailwind
- **Decision:** CT209 and CT210 serve Labs from Next.js 16.5.3, React 19.3.1, and Tailwind CSS 4.3.5. TypeScript stays on 6.0.3 while `eslint-config-next` peers below 6.1. Host monitoring uses node_exporter 1.13.1 and Grafana Alloy 1.23.0.
- **Why:** The owner required latest stable packages and components on the v2 hosts. Next.js 14 is end of life. Promtail is end of life.
- **When:** 2026-12-23
- **Do not:** Stay on Next.js 14 or React 18. Do not install TypeScript 7 until the Next lint config accepts it.

## D-QS-042: v2 hosts run latest stable Ubuntu LTS and Node LTS
- **Decision:** CT209 and CT210 run the latest stable Ubuntu LTS and Node LTS. Current versions are Ubuntu 26.04.1 LTS and Node 26.15.1. Stay on stable LTS releases, not interim Ubuntu or Node Current.
- **Why:** The owner required latest stable OS and runtime on the v2 hosts.
- **When:** 2026-12-23
- **Do not:** Stay on Ubuntu 24.04 or Node 20. Do not move to Ubuntu 26.10 or Node 27.

## D-QS-041: Park v1 and serve quantshift.io from v2
- **Decision:** Park v1 and point `quantshift.io`, `www`, `blue`, `green`, and `api` at the v2 hosts. LIVE is CT210 `v2-quantshift-green` (`10.92.3.105`). STANDBY is CT209 `v2-quantshift-blue` (`10.92.3.104`). Power off CT100, CT101, CT137, and CT138. Keep the GitHub repo, the `quantshift` database, snapshots, and PBS archives. Do not GitHub-archive `heybearc/quantshift`.
- **Why:** Backup gates passed, and the owner chose park plus apex cutover.
- **When:** 2026-12-23
- **Do not:** Start live capital. Delete v1 containers or the old database. Run the Level B archive script. Deploy v1 `main` onto the v2 hosts.

## D-QS-040: v2 test site stays off v1 LIVE
- **Decision:** Host the v2 simulation UI at `https://v2.quantshift.io` on CT209 `v2-quantshift-blue` (`10.92.3.104`) and CT210 `v2-quantshift-green` (`10.92.3.105`). Leave `quantshift.io` on v1 LIVE. Do not deploy v2 onto CT137, CT138, or CT100.
- **Why:** The owner wants a live test URL without cutting over the public v1 site.
- **When:** 2026-12-23
- **Do not:** Switch HAProxy or apex DNS to v2. Do not start live capital.

## D-QS-039: Freeze v1 with a tag and archive branch
- **Decision:** Keep v1 history as annotated tag `v1-final` at LIVE `9fa1103` and branch `archive/v1` at `main` `4c8f0de`. Keep `heybearc/quantshift`. Do not GitHub-archive or fork the repo.
- **Why:** v2 still needs this repository. A tag plus archive branch preserves v1 without a second remote.
- **When:** 2026-12-23
- **Do not:** Run the Level B archive script that archives the whole GitHub repo.

## D-QS-038: QuantShift is pre-production; rebuild v2 offline
- **Decision:** QuantShift is pre-production. Build a clean v2 on `feature/v2-offline` in `/Users/cory/Projects/quantshift-v2`. Keep Labs, Governance, and Command, including the black-and-gold terminal and the 33 proposed routes. Current work is simulation only. Do not finish the legacy paper window as a v2 requirement, and do not deploy v2 onto the v1 STANDBY hosts.
- **Why:** The old paper gate and screens are not the product. A recovery point exists before any v1 cleanup.
- **When:** 2026-12-23
- **Do not:** Start live capital. Commit or deploy the v2 tree from this checkpoint. Reset the dirty main checkout or the `.cloudy-work` submodule.

## D-QS-037: AI crypto holds through the fill cost, and equity decides after the close
- **Decision:** Crypto AI opens at most two names on one 15-minute bar and holds a name for at least an hour unless the daily trend has turned. Equity AI judges the last finished daily bar after the close, including the weekend. A restart does not trade a bar that is already journaled.
- **Why:** Coinbase and Kraken fill costs are 40–60 bp each way, so a 15-minute scalp loses after costs. The weekend equity cycle used to refresh only the regime, so Friday's finished bar never reached the model.
- **When:** 2026-12-20
- **Do not:** Let the model send a broker order. Do not count AI closes toward the house gate. Do not start live capital.

## D-QS-036: The AI house book trades paper beside the rule books
- **Decision:** The model keeps its own paper books (`quantshift-ai-equity`, `quantshift-ai-crypto`, `quantshift-ai-kraken`, and the sprint twin). Those fills are recorded as trades and scored on Evaluation with the same after-cost rules. They do not spend house cash, do not close house positions, and do not count toward the house window gate. A larger role waits until the AI book has at least 10 window closes and a better expectancy than the house book.
- **Why:** A journal that only marks equity cannot be compared with house closes. A separate book makes the contest visible without mixing the samples.
- **When:** 2026-12-19
- **Do not:** Let the model send a broker order. Do not add AI closes to the house gate. Do not start live capital.

## D-QS-035: The paper window is scored on expectancy after costs
- **Decision:** Win rate is diagnostic. The house paper window passes only after four weeks, at least 10 closes from the washout, the volatility break, and Kraken band snap, positive expectancy after estimated fill cost, profit factor at least 1.3, and drawdown under 15%. A setup stands down after enough closes when expectancy is not positive. The clock restarted on 2026-12-18 and runs through about 2027-01-15. The 2026-12-15 window is closed and is not reused. Live capital stays off. The AI house book is scored beside the rule books (D-QS-036).
- **Why:** A 50% win rate can lose money, and a lower win rate can make money when winners are larger than losers. The previous gate treated 45% win rate as success.
- **When:** 2026-12-18
- **Do not:** Start live capital. Do not score this window on win rate. Do not let the shadow book send orders. Do not start CT101.



## D-QS-001: Container-first development
- **Decision:** All QuantShift development occurs on containers (qs-dashboard)
- **Why:** Consistent environment, no local dependency conflicts
- **When:** Established as standard practice
- **Pattern:** Local Mac for Windsurf/git, containers for builds/tests/execution
- **Canonical path:** `/opt/quantshift/apps/web` (Next.js), `/opt/quantshift/apps/bots` (Python bots)

## D-QS-002: Single container deployment
- **Decision:** QuantShift uses single container (qs-dashboard), not blue-green
- **Why:** Different deployment model than TheoShift/LDC Tools
- **When:** Infrastructure established
- **Container:** qs-dashboard
- **Status:** ⚠️ CHANGING - Migrating to blue-green deployment (Q1 2026)

## D-QS-003: Markdown file-based release notes
- **Decision:** Standardize on markdown files for release notes (not database-driven)
- **Why:** Industry standard, atomic deployment with code, version controlled, blue-green compatible
- **When:** 2026-01-25
- **Implementation:** `/release-notes/vX.Y.Z.md` with frontmatter, parsed at runtime
- **Reference:** `RELEASE-NOTES-STANDARDIZATION-REVISED.md`

## D-QS-004: Blue-green deployment migration
- **Decision:** Migrate QuantShift to blue-green deployment model
- **Why:** Zero-downtime deployments, safe testing on STANDBY, matches other apps, enables generic /bump workflow
- **When:** Planned Q1 2026 (after release notes standardization)
- **Implementation:** Second LXC container, HAProxy routing, shared PostgreSQL database
- **Reference:** `BUMP-WORKFLOW-COMPATIBILITY-ANALYSIS.md`

## D-QS-005: Consolidated roadmap
- **Decision:** Single ROADMAP.md as source of truth for all planning
- **Why:** Control plane best practices, single source of truth, clear priorities
- **When:** 2026-01-25
- **Supersedes:** Multiple scattered roadmaps and planning documents
- **Location:** `/ROADMAP.md`

## D-QS-006: Hot-standby git parity for bot containers
- **Decision:** Configure identical git capabilities on both bot containers (LXC 100 and LXC 101)
- **Why:** True hot-standby failover requires both containers to independently pull, commit, and push code
- **When:** 2026-01-25
- **Implementation:** Shared git credentials, identical user config, full submodule initialization on both containers
- **Containers:** LXC 100 (primary), LXC 101 (standby) - both at `/opt/quantshift`
- **Capabilities:** Both can pull from GitHub, commit changes, push updates, access governance files

## D-QS-013: Coinbase API workaround for crypto bot
- **Decision:** Use curated top-50 crypto list instead of dynamic `get_products()` API call
- **Why:** Coinbase REST client `get_products()` hangs indefinitely with no timeout support
- **When:** 2026-02-25
- **Impact:** Crypto bot can start and trade, but symbol universe is static (not dynamic)
- **Workaround:** Manually curated list of top 50 cryptos by market cap (same symbols API would return)
- **Future Fix:** Evaluate CoinGecko API or async/timeout wrapper for Coinbase API
- **Tracked in:** Known Bugs section of IMPLEMENTATION-PLAN.md

## D-QS-014: Lazy loading architecture pattern
- **Decision:** Always call `_ensure_symbols_loaded()` before iterating over `self.symbols` in strategy cycles
- **Why:** Symbols were `None` during iteration, preventing any symbol loading from occurring
- **When:** 2026-02-25
- **Context:** Lazy loading happened inside `get_market_data()`, but cycle iterated over symbols BEFORE calling that method
- **Implementation:** 
  - Call `_ensure_symbols_loaded()` at start of `run_strategy_cycle()`
  - Symbols load once on first cycle, cached for subsequent cycles
  - Applied to both AlpacaExecutor and CoinbaseExecutor
- **Impact:** Both equity (100 symbols) and crypto (50 symbols) bots now properly load symbols
- **Status:** ✅ PERMANENT - This is the correct architectural pattern

## D-QS-015: Phase 1.5 Critical Safety Features - Capital protection first
- **Decision:** Implement Phase 1.5 safety features BEFORE live trading with real money
- **Why:** $2600 portfolio cannot afford losses due to app failures; capital protection is priority over features
- **When:** 2026-02-27
- **Context:** Architecture review revealed modular monolith is RIGHT for scale, but has 7 critical safety gaps
- **Implementation:** 
  - Emergency kill switch (Redis-based remote stop)
  - Bracket orders (atomic entry+SL+TP, broker-enforced protection)
  - Hard position limits (code-enforced: 10% max position, 5 max positions, 3% daily loss)
  - Position recovery on startup (sync broker reality to database)
  - Graceful strategy failure handling (isolate failures, disable bad strategies)
  - Atomic performance tracking (prevent race conditions)
  - Comprehensive safety testing (all failure scenarios)
- **Timeline:** 24 hours implementation + 2-4 weeks paper trading validation + 6-8 weeks gradual deployment
- **Deployment Plan:** Start with $200 live, scale to $2600 over 6-8 weeks (double every 2 weeks if successful)
- **Risk Budget:** 10% max position, 5 max positions, 3% daily loss limit, 15% max total risk
- **Success Criteria:** Zero stuck positions, zero limit violations, all bracket orders working, 4 consecutive weeks successful paper trading
- **Reference:** IMPLEMENTATION-PLAN.md Phase 1.5, TASK-STATE.md
- **Key Insight:** Bracket orders solve biggest concern - positions protected by broker even if bot crashes
- **Architecture Assessment:** Modular monolith appropriate for $2600-$50K scale, NOT microservices

## D-QS-007: Industry-standard monorepo structure
- **Decision:** Restructure to industry-standard monorepo with all apps in `apps/` directory
- **Why:** Eliminate confusion, consistent organization, matches industry best practices
- **When:** 2026-01-25
- **Implementation:** Move Next.js app from root to `apps/web/`, Python bots already in `apps/bots/`
- **Structure:** `apps/web/` (Next.js), `apps/bots/` (Python), `packages/` (shared code)
- **Impact:** Updated deployment scripts, PM2 config, documentation, container paths
- **Benefit:** Crystal clear organization, no future confusion about app locations
- **Critical lesson:** .env files don't move with git - must be recreated on container after restructure
- **Container .env location:** `/opt/quantshift/apps/web/.env` (not in git, contains DATABASE_URL, JWT_SECRET)

## D-QS-008: User-Facing Release Notes Standard

**Date:** 2026-01-25  
**Status:** Implemented  
**Context:** Release notes were developer-focused (technical details, infrastructure changes) instead of user-facing (benefits, features, improvements).

**Decision:**
- Release notes must be written for end users, not developers
- Focus on benefits and what users can do, not implementation details
- Use clear, simple language without technical jargon
- Follow standard format: New Features, Improvements, Bug Fixes
- Created control plane standard at `.cloudy-work/_cloudy-ops/standards/RELEASE-NOTES-STANDARD.md`
- Standard applies to all Cloudy-Work apps (TheoShift, LDC Tools, QuantShift)

**Rationale:**
- Users don't care about "Configured LXC 101 as hot-standby" - they care about "99.9% uptime"
- Release notes are communication tools, not technical documentation
- Consistent format across all apps improves user experience

**Implementation:**
- Rewrote v1.0.0, v1.1.0, v1.2.0 to be user-facing
- Banner now shows latest version from markdown files (not database)
- All future releases must follow the standard

---

## D-QS-009: Blue-Green Deployment Infrastructure

**Date:** 2026-01-26  
**Status:** ✅ Implemented  
**Context:** QuantShift was using single container deployment (qs-dashboard). Needed to migrate to blue-green model for zero-downtime deployments and to align with TheoShift/LDC Tools patterns.

**Decision:**
- Implement blue-green deployment infrastructure for QuantShift admin web application
- CT 137 renamed to `quantshift-blue` @ 10.92.3.29:3001 (Blue environment)
- CT 138 cloned as `quantshift-green` @ 10.92.3.30:3001 (Green environment)
- HAProxy (10.92.3.26) routes traffic to LIVE environment
- Both environments share PostgreSQL database (10.92.3.21)
- NPM handles SSL termination, routes to HAProxy
- Blue is initial LIVE environment

**Rationale:**
- Zero-downtime deployments - deploy to STANDBY, test, then switch
- Quick rollback capability - switch back to previous environment instantly
- Safe testing - validate new releases on STANDBY before going LIVE
- Consistency - matches TheoShift and LDC Tools deployment patterns
- Enables generic `/bump` workflow integration

**Implementation:**
- Cloned CT 137 to CT 138 (full disk clone)
- Configured HAProxy backends for blue and green
- Fixed HAProxy health check (uses `/` instead of `/api/health`)
- Updated NPM proxy host for quantshift.io to route through HAProxy
- Both environments operational and healthy

**References:**
- `docs/BLUE-GREEN-SWITCHING.md` - Switching runbook
- `docs/HAPROXY-QUANTSHIFT-CONFIG.md` - HAProxy configuration
- `docs/NPM-PROXY-HOSTS-CONFIG.md` - NPM configuration
- `docs/DNS-SETUP-GUIDE.md` - DNS setup

**Supersedes:** D-QS-002 (Single container deployment)  
**Related:** D-QS-004 (Blue-green deployment migration - now complete)

---

## D-QS-010: LIVE/STANDBY Environment Indicator

**Date:** 2026-01-29  
**Status:** ✅ Implemented  
**Context:** Users needed visual feedback about which environment (LIVE or STANDBY) they were viewing in the blue-green deployment setup.

**Decision:**
- Implement discrete LIVE/STANDBY environment indicator in navigation footer
- Indicator shows container color (blue/green) with opacity and emoji for status
- Component queries HAProxy via SSH to determine authoritative LIVE/STANDBY status
- Pattern promoted to control plane for all blue-green apps

**Implementation:**
- Created `ServerIndicator` React component (`apps/web/components/server-indicator.tsx`)
- Created `/api/system/server-info` API endpoint to query HAProxy
- Container color determines dot color (blue container = blue dot, green = green)
- Status determines opacity (LIVE = 100%, STANDBY = 50%) and emoji (⚡ LIVE, ○ STANDBY)
- Tooltip shows full details: server, status, container ID, IP

**Rationale:**
- Prevents accidental changes to wrong environment
- Provides immediate visual feedback
- Non-intrusive design (discrete dot in footer)
- HAProxy is authoritative source of truth (D-008)

**Control Plane Policy:** `.cloudy-work/_cloudy-ops/policy/live-standby-indicator.md`

---

## D-QS-011: SSH Key Setup for Blue-Green Containers

**Date:** 2026-01-29  
**Status:** ✅ Implemented  
**Context:** LIVE/STANDBY indicator requires containers to query HAProxy configuration via SSH.

**Decision:**
- Configure passwordless SSH access from both blue and green containers to HAProxy
- Use RSA 4096-bit keys for authentication
- Add HAProxy to containers' known_hosts
- Create automated setup script for all blue-green apps

**Implementation:**
- Generated SSH keys on quantshift-blue (10.92.3.29)
- Generated SSH keys on quantshift-green (10.92.3.30)
- Copied public keys to HAProxy authorized_keys (10.92.3.26)
- Created `setup-blue-green-ssh.sh` automation script
- Script supports all apps (theoshift, ldc-tools, quantshift)

**Rationale:**
- Enables real-time HAProxy config queries
- Secure authentication without passwords
- Automated setup reduces manual errors
- Reusable pattern for all blue-green deployments

**Control Plane Script:** `.cloudy-work/_cloudy-ops/scripts/setup-blue-green-ssh.sh`

---

## D-QS-012: Control Plane Promotion of Blue-Green Patterns

**Date:** 2026-01-29  
**Status:** ✅ Implemented  
**Context:** Blue-green deployment patterns and LIVE/STANDBY indicator needed to be standardized across all apps.

**Decision:**
- Promote HAProxy blue-green configuration standard to control plane
- Promote LIVE/STANDBY indicator pattern to control plane
- Promote SSH setup requirements and automation to control plane
- Document all patterns for reuse across TheoShift, LDC Tools, and QuantShift

**Implementation:**
- Created `haproxy-blue-green-standard.md` policy
- Enhanced `live-standby-indicator.md` with SSH setup documentation
- Created `setup-blue-green-ssh.sh` automation script
- Updated validation checklists
- Added troubleshooting guides

**Rationale:**
- Consistent deployment patterns across all apps
- Reduces duplication of effort
- Standardized troubleshooting procedures
- Single source of truth for blue-green deployments

**Control Plane Policies:**
- `.cloudy-work/_cloudy-ops/policy/haproxy-blue-green-standard.md`
- `.cloudy-work/_cloudy-ops/policy/live-standby-indicator.md`
- `.cloudy-work/_cloudy-ops/scripts/setup-blue-green-ssh.sh`

## D-QS-021: Estimated fill cost stays outside the paper account
- **Decision:** The dashboard shows an estimated cost beside each paper result. Equity uses 1 bp of slippage. Coinbase uses 60 bp. Kraken uses 40 bp. That cost is not taken from cash, and it does not change which orders are placed. Putting the spread and the commission inside the fill waits until the current paper window ends.
- **Why:** A costed fill would change cash and which trades survive, and that would restart the paper clock again. The operator still needs to see the cost.
- **When:** 2026-10-20. Shipped in v1.18.5 (`09fccc5`).
- **Do not:** Charge the estimate during this window, or restart the bots to make the dashboard change.

## D-QS-020: Coinbase and Kraken no longer share one crypto book
- **Decision:** Coinbase paper trading is long only and runs the washout and the volatility break. Kraken runs those two plus the 15-minute band snap, may short, and uses no leverage. The snap stands down when the hourly bar breaks out of a squeeze. A loaded crypto setup turns off only after 30 closes, a hit rate under 35%, and a profit factor under 1. The paper clock restarted on 2026-10-19 and runs through about 2026-11-16.
- **Why:** The Coinbase band snap was a long-only fade of wide stretches and was losing. The same snap on Kraken, with shorts and a tighter reward, was not. A faster bar was considered and rejected. A day-trading book was considered and rejected.
- **When:** 2026-10-20
- **Do not:** Put the band snap back on Coinbase, shorten the Kraken bar, build a day-trading book, reset the Kraken gap under $5,000, or start live capital.
- **Supersedes:** The "both books run the band snap" part of D-QS-018.

## D-QS-019: No saved custom dashboards
- **Decision:** Do not add a user-saved dashboard layout. The default dashboard is the product.
- **Why:** One operator. The missing piece was the whole result (closed plus open), which v1.18.4 shows. A layout builder does not answer whether the books are making money.
- **When:** 2026-10-19
- **Do not:** Put it on the plan ahead of the paper window, sparklines, or the daily email.

## D-QS-018: Crypto noise is a third setup, the band snap
- **Status:** Superseded in part by D-QS-020. Coinbase no longer runs the band snap.
- **Decision:** Coinbase and Kraken paper trading keep the washout and the volatility break, and add BandSnapSetup. It fades a finished 15-minute tag of a Bollinger band back to the middle, risks 0.25% of that setup's slice, and closes after three hours. Coinbase stays long only and skips a snap narrower than 1.2%. Kraken may short and skips a snap narrower than 0.6%. The new setup gets about a third of each crypto book. Fills stay tagged BandSnapSetup. Position caps and cash caps stay put.
- **Why:** The two swing setups skip most of the day's movement. A separate mean-reversion setup can use that noise without loosening the swing rules.
- **When:** 2026-10-16
- **Do not:** Flatten books, reset the Kraken paper gap, start live capital, or move the 2026-10-13 clock. Score the band snap on its own.

## D-QS-017: Crypto and Kraken use two setups, equity keeps seven
- **Status:** Superseded for the equity book by D-QS-027. Coinbase and Kraken are unchanged.
- **Decision:** Coinbase and Kraken paper trading use the daily washout setup and a volatility-break setup. Equity stays on its seven strategies. Coinbase is long only. Kraken may short. Leverage stays at 1. Coinbase may hold 12 names and Kraken 8, and the cash limits still bind first. The licensed chart source stays out of the repo.
- **Why:** The same seven equity strategies were the wrong game for those books, and the washout alone is too quiet for a market that moves all day.
- **When:** 2026-10-16
- **Do not:** Flatten books to switch setups, start live capital, or move the 2026-10-13 paper-window clock.

## D-QS-016: Paper window restart on 2026-10-13
- **Decision:** The Phase 1.5.9 clock restarted on 2026-10-13. Crypto simulated cash starts at $10,000. Kraken simulated cash starts at $5,000 and stays in simulation. Alpaca paper positions were closed. The Alpaca paper account balance was not rewritten to $100,000.
- **Why:** The prior window already failed must-pass checks. Crypto had no stored stops, and equity was over its position cap.
- **When:** 2026-10-13
- **Do not:** Start live capital before four clean weeks, or turn Kraken simulation off.

## D-QS-015: MCP Tool Traffic Switch State Tracking Issue

**Date:** 2026-03-05  
**Status:** ⚠️ Known Issue  
**Context:** Deploying Phase 5.2 monitoring dashboard to production, MCP tool reported successful traffic switch but HAProxy routing unchanged.

**Issue:**
- MCP `switch_traffic` tool reports "Traffic switch complete" with success message
- HAProxy deployment status shows GREEN still LIVE (not BLUE as reported)
- Production traffic continues routing to GREEN despite switch command
- Monitoring page deployed to BLUE but inaccessible on production URL

**Root Cause:**
- MCP tool state tracking doesn't match actual HAProxy backend routing
- Tool updates internal state but HAProxy configuration not actually changed
- Possible HAProxy config update failure or state sync issue

**Workaround:**
- Deploy code to both BLUE and GREEN to ensure production availability
- Verify actual HAProxy routing via direct backend testing (curl to IPs)
- Don't rely solely on MCP tool status for deployment verification

**Impact:**
- Monitoring dashboard 404 on production URL
- Confusion about which server is actually serving production traffic
- Deployment workflow interrupted

**Next Steps:**
- Investigate MCP tool HAProxy integration
- Verify HAProxy configuration update mechanism
- Consider manual HAProxy verification step in deployment workflow

## D-QS-022: Standby takes the books only when the whole primary is quiet
- **Decision:** The standby host has a Kraken service, left stopped. Failover starts equity, Coinbase, and Kraken together, and only after all three heartbeats are stale. Standby Redis stays a replica of the primary so a standby process cannot take the lock on its own.
- **Why:** Kraken had no standby service. Standby Redis had become its own master, so a start there could trade the same paper books. One stale book is a process restart, not a host failure.
- **When:** 2026-10-27. Shipped in v1.18.7 (`97ccab1`).
- **Do not:** Leave a standby bot running beside the primary, or fail over because a single book missed a heartbeat.

## D-QS-023: A paper close is a closed trade, and the window restarted
- **Decision:** A paper exit updates the open trade to closed, with price, time, and result, for equity, Coinbase, and Kraken. The performance page scores those closed trades. The 2026-10-19 window was discarded. The clock runs 2026-11-06 through about 2026-12-04.
- **Why:** The bots only inserted open rows, so the gate had zero closed trades. Estimated fill cost stays beside the result.
- **When:** 2026-11-06. Shipped in v1.18.8 (`e3d8c5d`).
- **Do not:** Start live capital, loosen the quiet-hour gates, or put spread and commission inside the fill before this window ends.

## D-QS-024: Kraken Sprint is a fourth paper book
- **Decision:** `quantshift-kraken-sprint` is its own $5,000 Kraken simulation. It takes a 15-minute break only when the target is at least 1%. Shorts are allowed. Leverage stays at 1. Equity, Coinbase, and the existing Kraken book stay on their current setups.
- **Why:** A faster book has to clear the 40 bp cost on its own cash, without restarting the validation window.
- **When:** 2026-11-06. Shipped in v1.19.0 (`8ff3e86`).
- **Do not:** Put the sprint setup on the other books, widen the name lists, or start live capital.

## D-QS-025: A daily-loss latch ends when the book is back inside the limit
- **Decision:** The breaker is scored from current equity on each check, and a new day resets the daily start. A Kraken or sprint restart restores free cash from closed-trade results, then saves that cash.
- **Why:** Friday's latch still blocked Monday while both books were green. A restart had refilled cash from the $5,000 start.
- **When:** 2026-11-09. Shipped in v1.19.1 (`473d88b`).
- **Do not:** Loosen the 5% daily-loss limit or the quiet-hour gates.

## D-QS-028: A personal book is paper, and community strategies stay off the house books
- **Decision:** A user follows the house books or gets a personal paper bot per broker. Paper is always available. Alpaca, Coinbase, and Kraken have paper executors. Any other broker gets a stopped paper slot until an adapter exists. A published strategy note can be marked on that personal paper book only. It does not place an order and it does not change the house books.
- **Why:** The house paper window has to keep its own strategies. Credentials and balances wait for each adapter.
- **When:** 2026-11-19. Desk is on green STANDBY at `6d9a23a`. LIVE stays blue.
- **Do not:** Collect broker keys before the adapter exists. Do not run a community strategy on CT100.

## D-QS-029: Ready brokers store an encrypted user key
- **Decision:** Supersedes the credential sentence in D-QS-028. Alpaca (paper or live), Coinbase, and Kraken accept a user key. The key is checked, sealed with `BROKER_VAULT_KEY`, and used for balances and market orders. A live order needs confirmation. Schwab, IBKR, and Tradier stay listed without keys. Any other broker is a review request, not a connection.
- **Why:** A personal desk that cannot read a balance or send an order does not connect the user to their broker.
- **When:** 2026-11-19. Shipped in v1.20.0 (`c49f8e0`). LIVE is green. STANDBY is blue. The same vault key is on both nodes.
- **Do not:** Commit the vault key. Do not store a key for a broker that has no adapter. Do not run a community strategy on CT100.

## D-QS-034: A person closes their own holding; the house books stay automated
- **Decision:** My book Close sells only the size already held, at the market, while that session is open. A live close still needs confirmation. A sell larger than the holding is rejected. The house books do not take a manual order. An expired opening sell is replaced by a regular-session market close on the next equity cycle. Those reset closes stay outside the 2026-12-15 window.
- **Why:** The Monday opening sells expired with nothing filled. A customer ticket on the house book would change the scored window.
- **When:** 2026-12-14. Close is on STANDBY blue (`c5cc9ba`). The equity bot on CT100 was restarted at `c5cc9ba`. LIVE stays green on v1.22.1.
- **Do not:** Add limit, stop, or opening-auction choices to My book. Do not count the five Monday equity closes toward the new gate.

## D-QS-033: Try Composer first, then Grok if the journal or the pool is weak
- **Decision:** The first shadow-book trial stays on `composer-2.5`. Score `shadow_decisions` for a JSON reply whose model is `composer-2.5`, and watch the weekly pool on the quote-builder key. If the journal is weak or that pool drops too fast, set `SHADOW_MODEL_NAME=grok-4.7` and restart the bots. Leave Composer Fast off.
- **Why:** Composer is the low-cost model in the weekly pool. The Fast variant bills about six times as much. Grok draws the same pool faster.
- **When:** 2026-12-13. Dashboard shipped in v1.22.0 (`3cf388f`). The bots are not restarted yet.
- **Do not:** Switch before there is a journal to score. Do not commit the key. Do not give the agent tools.

## D-QS-032: The shadow book uses the Cursor plan and reads the daily trend
- **Decision:** The shadow book calls Cursor with `CURSOR_API_KEY` and `composer-2.5`, unless `SHADOW_MODEL_NAME` names another model that account can run. The agent has no tools. Equity still decides once a day, and crypto still decides on the 15-minute bar. Each name also carries the 5, 20, and 60 day move and where price sits in the 20-day range.
- **Why:** The quote builder already bills this key. A 15-minute bar alone hides a trend that is obvious on the daily chart.
- **When:** 2026-12-13.
- **Do not:** Commit the key. Do not give the agent tools. Do not send the shadow decision to a broker.

## D-QS-031: A model shadow book journals beside the live setups
- **Decision:** Each house book runs a shadow ledger. Equity decides once on a finished daily bar and may open at most two names that day. Coinbase, Kraken, and the sprint book decide on each finished 15-minute bar and choose how many of those bars to use. Shorts stay off unless that book already allows them. Size, position count, and cash still bind. The shadow does not send an order. The live setups are unchanged.
- **Why:** The washout and the squeeze stayed quiet, and the older equity rules traded too often. A second book can be scored on the same window without touching the broker.
- **When:** 2026-12-12.
- **Do not:** Let the shadow place a live or paper broker order. Do not raise the equity pace above two new names a day. Do not give Coinbase shorts.

## D-QS-030: The failed window is closed, and the next clock starts 2026-12-15
- **Decision:** Supersedes the "do not flatten" and "do not restart the clock" lines in D-QS-027. The 2026-11-06 window failed its win-rate gate and is not reused. The five equity longs left by the older strategies are sold at the next open. Kraken open rows with no live position are void, not scored. A sprint stop cannot enter again on the same 15-minute bar. The new clock runs 2026-12-15 through about 2027-01-12. The gate is unchanged: 10 closes across equity, Coinbase, and Kraken, win rate at least 45%, drawdown under 20%.
- **Why:** Those five longs had no exit under the washout and the volatility break. The Kraken journal still showed open trades on a flat cash book. The November sprint book re-entered a stop every minute.
- **When:** 2026-12-12.
- **Do not:** Start live capital. Do not loosen the washout or squeeze gates in this window. Do not count the Monday equity sells, the voided Kraken rows, or the November Bollinger closes toward the new gate.

## D-QS-027: Equity paper uses the washout and the volatility break
- **Decision:** The equity paper book leaves the seven older strategies. It runs the washout and the volatility break, long only, with no leverage. A name is sized in whole shares, at most 5% of equity. One decision per finished daily bar. The hourly bar used for the setup is the last finished hour. Open positions stay open. The band snap and the sprint stay off this book. The paper clock stays on 2026-11-06.
- **Why:** Coinbase and Kraken already use these setups. Equity was the only book still sending broker orders from the older seven.
- **When:** 2026-11-18
- **Do not:** Flatten the open equity book, restart the paper clock, put the band snap on equity, or turn Kraken simulation off.

## D-QS-026: One process per book, no Redis promotion
- **Decision:** Supersedes the promotion half of D-QS-022. CT100 runs one process per book. CT101 stays stopped. The spare monitor only logs stale heartbeats. It does not promote Redis or start bots. A repeated decision reuses a stable order id. Kraken stays in simulation.
- **Why:** Promoting Redis while CT100 was still trading could make both hosts masters of the same books. A restart must not send a second order for the same bar.
- **When:** 2026-11-17. On main at `ab7c61e`. Dashboard standby is green. Equity and Coinbase were restarted onto that commit. Both Kraken books were already on it.
- **Do not:** Turn Kraken `simulation_mode` off. The live Kraken class has no strategy cycle. Do not start the CT101 bots.

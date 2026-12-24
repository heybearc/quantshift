# QuantShift Production Roadmap

**Last Updated:** 2026-12-24
**Current Status:** QuantShift is pre-production (D-QS-038). v1 is parked (D-QS-041). `/ship` and `/sync` release v2 Labs (D-QS-046). `quantshift.io` serves v2.0.0 on LIVE BLUE CT209. STANDBY GREEN CT210 has QS-07 Command at `007fdce`. Hosts run Ubuntu 26.04.1 LTS and Node 26.15.1 (D-QS-042). Labs runs Next.js 16.5.3 (D-QS-043). No live money.

## Backlog
- v1 is parked and apex serves v2. MCP maps CT209/CT210 and pulls `main`. Remaining: Level C deletion later.
- [x] QS-05 experiments: six equal-start books, Moonshot, scripted Arena, read-only ingestion, frozen 30-day pilot. Shipped in v2.0.0. Date: 2026-12-24
- [x] QS-06 governance: registry, candidate 184, independent validation, scoped approval, champion/challenger, rollback. Shipped in v2.0.0. Date: 2026-12-24
- [x] v2.0.0 `/ship` and `/sync`. LIVE BLUE CT209. STANDBY GREEN CT210. Date: 2026-12-24
- [x] QS-07 Command: simulation mandate, arbitration, interventions, briefing, request 472. On STANDBY GREEN CT210. Date: 2026-12-24
- QS-08 operational readiness. QS-09 live capital stays out of scope.
- [x] Labs upgraded to Next.js 16.5.3, React 19.3.1, and Tailwind 4.3.5 on CT209/CT210. Date: 2026-12-23
- Do not deploy parked v1 onto CT209/CT210.

---

## 🎯 MISSION: Production-Ready Adaptive Trading System

Build a fully adaptive, multi-strategy trading system with regime detection, advanced risk management, and institutional-grade monitoring — all while running continuous paper trading validation.

**Timeline:** 6-8 weeks to production-ready
**Approach:** Build and test incrementally, deploy features as they're completed
**Validation:** Continuous paper trading throughout development

---

## ✅ COMPLETED (Feb 25, 2026)

### Strategy Development
- ✅ Backtested 3 strategies (RSI 57.5% WR, Bollinger 58.6% WR, Breakout pending)
- ✅ All 3 strategies deployed (BollingerBounce, RSIMeanReversion, BreakoutMomentum)
- ✅ Multi-strategy orchestrator running
- ✅ Backtest framework created (Yahoo Finance data, reusable scripts)
- ✅ Bot framework supports BaseStrategy pattern

### Infrastructure
- ✅ Web app blue-green deployment (CT 137 blue, CT 138 green)
- ✅ Bot primary-standby failover (CT 100 primary, CT 101 standby)
- ✅ Redis master-slave replication working
- ✅ Fixed positions duplicate key bug
- ✅ Fixed crypto bot positions sync issue
- ✅ Wired all dashboard pages for both bots (Trades, Positions, Performance)
- ✅ Dashboard shows combined portfolio + per-bot breakdown
- ✅ Database schema supports multi-bot tracking

### Symbol Universe Expansion
- ✅ Equity bot: 100 symbols (S&P 100 + high volume stocks)
- ✅ Crypto bot: 50 symbols (top cryptos by market cap)
- ✅ Lazy loading architecture implemented
- ✅ Fixed Coinbase API hang (using curated list workaround)

### Bot Status
- ✅ equity-bot: RUNNING with 3 strategies on 100 symbols
- ✅ crypto-bot: RUNNING with 3 strategies on 50 symbols
- ✅ Both bots heartbeating to database every 30s
- ✅ Both bots showing PRIMARY status in dashboard

---

## 🚀 PRODUCTION ROADMAP

### **PHASE 0: Monitoring & Automated Failover** (Week 1 - Foundation)
**Goal:** Production-grade monitoring and automated failover for real money trading

**Architecture Pattern:** Active-Standby (NOT blue-green)
- Primary bot (CT 100): ACTIVE, trades live
- Standby bot (CT 101): HOT STANDBY, monitors primary, ready to take over
- Only ONE bot trades at a time (can't have two bots on same account)
- Failover on primary failure (heartbeat timeout)

#### 0.1 Redis Configuration & Capacity Planning (2 hours) ✅ COMPLETE
- [x] ✅ Redis replication already working (master → slave)
- [x] ✅ Configure maxmemory limits on both containers
  - Set `maxmemory 512mb` (current usage: 2.34 MB, projected: ~10 MB)
  - Set `maxmemory-policy allkeys-lru` (evict least recently used)
  - Enable RDB snapshots: `save 900 1` (backup every 15 min)
  - Apply to both primary (10.92.3.27) and standby (10.92.3.28)
  - Verify with `redis-cli -a 'Cloudy_92!' CONFIG GET maxmemory`
- [x] ✅ Test Redis failover procedure
  - Promote standby to master: `redis-cli SLAVEOF NO ONE`
  - Verify primary can become slave
  - Document failover steps (docs/REDIS-FAILOVER-PROCEDURE.md)

#### 0.2 Prometheus Metrics Integration (2 days) ✅ COMPLETE
- [x] ✅ Add prometheus_client to bot dependencies
  - Add to `requirements.txt`: `prometheus-client==0.19.0`
  - Install on both primary and standby
- [x] ✅ Export health metrics from bots
  - Heartbeat timestamp: `quantshift_heartbeat_seconds{bot="equity"}`
  - Cycle duration: `quantshift_cycle_duration_seconds{bot="equity"}`
  - Cycle errors: `quantshift_cycle_errors_total{bot="equity",error_type="timeout"}`
  - Symbols loaded: `quantshift_symbols_loaded{bot="equity"}`
- [x] ✅ Export business metrics
  - Portfolio value: `quantshift_portfolio_value_usd{bot="equity"}`
  - Daily P&L: `quantshift_daily_pnl_usd{bot="equity"}`
  - Open positions: `quantshift_positions_open{bot="equity"}`
  - Signals generated: `quantshift_signals_generated_total{bot="equity",strategy="bollinger"}`
  - Orders executed: `quantshift_orders_executed_total{bot="equity"}`
- [x] ✅ Create /metrics HTTP endpoint
  - Run on port 9200 (equity), 9201 (crypto)
  - Accessible for Prometheus scraping
- [x] ✅ Configure Prometheus scraping
  - Add scrape configs for both bots on both containers
  - Scrape interval: 15s
  - Test metrics collection (CT 150: 10.92.3.2:9090)

#### 0.3 Grafana Dashboards (1 day) ✅ COMPLETE
- [x] ✅ Create "System Health" dashboard
  - Bot heartbeat status (PRIMARY vs STANDBY)
  - Last heartbeat time
  - Cycle duration trends
  - Error rates
  - Symbols loaded count
  - **Imported:** http://10.92.3.2:3000/d/2d9fac42-e2e2-44c3-8976-0f6e80d3f45b/quantshift-system-health
- [x] ✅ Create "Trading Performance" dashboard
  - Portfolio value over time
  - Daily P&L chart
  - Open positions count
  - Win rate by strategy
  - Signals vs orders (conversion rate)
  - **Imported:** http://10.92.3.2:3000/d/8f5d33d7-9d88-47a1-8421-73f7c1dced71/quantshift-trading-performance
- [ ] Create "Component Status" dashboard (for debugging) - OPTIONAL
  - Market data fetch times
  - Sentiment API latency
  - ML regime detection time
  - Redis operation latency
- [ ] Add alert panels - FUTURE ENHANCEMENT
  - Show active alerts
  - Alert history

#### 0.4 Automated Failover Monitor (1 day) ✅ COMPLETE
- [x] ✅ Create failover monitor script on standby
  - Monitor primary bot heartbeat from database
  - Check every 10 seconds
  - Trigger failover if heartbeat > 60 seconds old
  - **Script:** infrastructure/scripts/failover_monitor.py
- [x] ✅ Implement failover procedure
  - Log failover event
  - Promote standby Redis to master: `SLAVEOF NO ONE`
  - Update bot status in database to PRIMARY
  - Start standby bot processes
  - Send alert notification
- [x] ✅ Create systemd service for failover monitor
  - `quantshift-failover-monitor.service`
  - Runs on standby only (CT 101)
  - Auto-restart if monitor crashes
  - **Status:** Active (running for 21+ hours)
- [ ] Test failover end-to-end - PENDING
  - Stop primary bot
  - Verify standby takes over in < 30 seconds
  - Verify no data loss
  - Test failback (primary recovers)

#### 0.5 Systemd Watchdog Integration (1 day) ✅ COMPLETE
- [x] ✅ Add systemd watchdog to bot processes
  - Install `systemd-python` package
  - Add `WatchdogSec=90s` to service files
  - Send `WATCHDOG=1` notification every cycle
  - Systemd auto-restarts if no notification in 90s
  - **Implementation:** run_bot_v3.py line 489-492
- [x] ✅ Test watchdog behavior
  - Watchdog notifications confirmed in logs
  - Auto-restart configured (RestartSec=10s)
- [x] ✅ Add watchdog metrics
  - `quantshift_watchdog_notifications_total` implemented in metrics.py

#### 0.6 Position Recovery on Startup (2 hours) ✅ COMPLETE
- [x] ✅ Implement position loading from Redis
  - Load positions from `bot:{bot_name}:position:*` keys
  - Reconcile with broker API (handle discrepancies)
  - Resume managing existing positions
  - Log recovery status (positions loaded, discrepancies found)
  - **Implementation:** run_bot_v3.py _recover_positions() method
  - **Risk validation:** Over-leverage detection on recovery
  
- [x] ✅ Add graceful shutdown position saving
  - Save all open positions to Redis before shutdown
  - Close positions safely if configured
  - Test shutdown handler with SIGTERM

#### 0.7 Stop-Loss/Take-Profit Order Placement (3 hours) ✅ COMPLETE
- [x] ✅ Implement Coinbase stop-loss orders
  - Use Coinbase Advanced Trade API stop orders
  - Handle order placement errors
  - Track SL/TP orders in database
  - **Implementation:** executors/coinbase_executor.py _place_stop_loss_order()
  
- [x] ✅ Implement Alpaca stop-loss orders
  - Use StopOrderRequest for SL, LimitOrderRequest for TP
  - Handle partial fills
  - Update position tracking
  - **Implementation:** executors/alpaca_executor.py lines 288-315
  - **Strategy integration:** All strategies calculate SL/TP (bollinger_bounce, rsi_mean_reversion, ma_crossover, breakout_momentum)

#### 0.8 ML Model Training & Deployment (1 hour) ✅ COMPLETE
- [x] ✅ Train ML regime classifier
  - Run `train_ml_regime_classifier.py` on 2 years SPY data
  - Validate 91.7% accuracy target
  - Save model to `/opt/quantshift/models/regime_classifier.pkl`
  - Deploy to primary and standby servers
  - **Status:** Trained Feb 22, 2026 (91.7% test accuracy)
  
- [x] ✅ Train RL position sizing agent
  - Installed dependencies: `gymnasium>=0.29.0`, `stable-baselines3>=2.2.0`
  - Trained PPO agent for 100,000 timesteps (~2 minutes)
  - Model saved to `/opt/quantshift/models/rl_position_sizer.zip`
  - Deployed to primary (CT 100) and standby (CT 101) servers
  - **Status:** Trained Feb 26, 2026
  - **Note:** Bot not currently using RL for position sizing (future integration)

#### 0.9 ML Model Lifecycle Management (4 hours) ✅ COMPLETE (Backend)
- [x] ✅ **Automated Retraining Pipeline**
  - Cron job for weekly model retraining (Sundays 2 AM UTC)
  - Model performance monitoring (accuracy drift detection)
  - Automatic rollback if new model performs worse
  - Model versioning (keep last 3 versions)
  - **Script:** `/opt/quantshift/scripts/retrain_ml_models.sh`
  - **Cron:** `0 2 * * 0` (verified active)
  
- [ ] **Admin UI for ML Operations** - FUTURE ENHANCEMENT
  - "Train Models" button (triggers training job)
  - Model performance dashboard (accuracy, last trained, version)
  - Manual model rollback capability
  - Training job status/logs viewer
  - Schedule configuration (weekly/monthly/manual)
  - **Note:** Manual operations documented in docs/ML_LIFECYCLE_MANAGEMENT.md
  
- [x] ✅ **Model Monitoring & Alerts**
  - Daily monitoring script (6 PM UTC)
  - Alert if accuracy drops below 75%
  - Model age tracking (warns if > 30 days)
  - **Script:** `/opt/quantshift/scripts/monitor_ml_models.sh`
  - **Cron:** `0 18 * * *` (verified active)
  - **Docs:** docs/ML_LIFECYCLE_MANAGEMENT.md

**Deliverable:** Production-ready monitoring, automated failover, and resilient infrastructure

---

### **PHASE 1: Modular Bot Architecture** (Week 2-3) ✅ COMPLETE (Feb 27, 2026)
**Goal:** Multi-strategy architecture with independent strategy modules and performance tracking

**Modular Architecture Implemented:**
```
┌─────────────────────────────────────────────────────────────┐
│                    Bot Core (run_bot_v3.py)                 │
│  - Heartbeat & Health Monitoring                            │
│  - Primary/Standby Failover Logic                           │
│  - Database Connection Management                           │
│  - Metrics Collection (Prometheus)                          │
└──────────────────┬──────────────────────────────────────────┘
                   │
         ┌─────────┴─────────┐
         │                   │
    ┌────▼────┐        ┌────▼────────────────────────────┐
    │ Executor│        │  StrategyOrchestrator           │
    │ (Alpaca)│        │  - Multi-strategy coordination  │
    └────┬────┘        │  - Capital allocation (33/33/34)│
         │             │  - Signal aggregation           │
         │             │  - Conflict resolution          │
         │             └────┬────────────────────────────┘
         │                  │
         │        ┌─────────┼─────────┐
         │        │         │         │
         │   ┌────▼───┐┌───▼────┐┌──▼─────────┐
         │   │Bollinger││  RSI   ││ Breakout   │
         │   │ Bounce  ││  Mean  ││ Momentum   │
         │   │Strategy ││Reversion││ Strategy   │
         │   └────┬────┘└───┬────┘└──┬─────────┘
         │        │         │         │
         │        └─────────┼─────────┘
         │                  │
         │            ┌─────▼──────┐
         │            │  Signals   │
         │            │ (metadata) │
         │            └─────┬──────┘
         │                  │
         └──────────────────▼
                    Execute Orders
                         │
              ┌──────────┼──────────┐
              │          │          │
         ┌────▼────┐┌───▼────┐┌───▼──────────┐
         │Position ││ Redis  ││ Performance  │
         │Database ││ State  ││   Tracker    │
         └─────────┘└────────┘└──────────────┘
```

**Key Architectural Principles:**
1. **Strategy Independence:** Each strategy is self-contained, implements BaseStrategy interface
2. **Loose Coupling:** Strategies don't know about each other or the orchestrator
3. **Single Responsibility:** Each component has one job (strategy logic, execution, state, metrics)
4. **Pluggable Design:** New strategies can be added without modifying existing code
5. **Observable:** All components emit structured logs and Prometheus metrics

#### 1.1 Strategy Implementation ✅ COMPLETE
- [x] ✅ **RSI Mean Reversion Strategy**
  - File: `packages/core/src/quantshift_core/strategies/rsi_mean_reversion.py`
  - Entry: RSI < 35 (oversold, relaxed from 30 for more signals)
  - Exit: RSI > 65 (overbought, tightened from 70 for earlier exits)
  - Stop loss: 2.0×ATR, Take profit: 3.0×ATR
  - Backtest validated: 57.5% WR, 16.82% return, 1.99x profit factor
  - **Status:** Active in production with 33% capital allocation
  
- [x] ✅ **Breakout Momentum Strategy**
  - File: `packages/core/src/quantshift_core/strategies/breakout_momentum.py`
  - Entry: Price breaks 20-day high + volume > 1.5x average
  - Exit: Trailing stop at 1.5×ATR OR price breaks 10-day low
  - Risk: 1% per trade, 3:1 reward-risk ratio
  - **Status:** Active in production with 34% capital allocation
  
- [x] ✅ **Bollinger Bounce Strategy** (pre-existing)
  - File: `packages/core/src/quantshift_core/strategies/bollinger_bounce.py`
  - Entry: Price touches lower Bollinger Band + RSI < 45
  - Exit: Price reaches upper Bollinger Band OR stop loss
  - Backtest validated: 58.6% WR
  - **Status:** Active in production with 33% capital allocation

- [x] ✅ **MA Crossover Strategy** (available but not active)
  - File: `packages/core/src/quantshift_core/strategies/ma_crossover.py`
  - **Status:** Implemented, can be activated via config

#### 1.2 Multi-Strategy Orchestration ✅ COMPLETE
- [x] ✅ **StrategyOrchestrator class**
  - File: `packages/core/src/quantshift_core/strategy_orchestrator.py`
  - Manages 3 strategies simultaneously in production
  - Capital allocation: 33% Bollinger, 33% RSI, 34% Breakout
  - Signal aggregation from all active strategies
  - Conflict resolution (multiple strategies can signal same symbol)
  - Metadata tagging: Each signal tagged with originating strategy
  
- [x] ✅ **Strategy allocation system**
  - Configuration: `config/equity_config.yaml`
  - Current allocation: Equal split across 3 strategies
  - Per-strategy capital allocation enforced
  - Regime-based dynamic allocation (ML classifier enabled)
  
- [x] ✅ **Performance tracking per strategy**
  - Database table: `strategy_performance` (created Feb 27)
  - Tracks: P&L, win rate, Sharpe ratio, profit factor, max drawdown per strategy
  - API endpoint: `/api/bot/strategy-performance` (implemented)
  - Frontend: Performance page with strategy breakdown table
  - Backend: `StrategyPerformanceTracker` class (ready for integration)
  - **Status:** Infrastructure complete, needs bot integration (final step)

#### 1.3 Advanced Features ✅ COMPLETE
- [x] ✅ **ML Regime Detection**
  - RandomForest classifier with 91.7% accuracy
  - Dynamically adjusts strategy allocation based on market regime
  - Integrated into StrategyOrchestrator
  
- [x] ✅ **Risk Management Integration**
  - Portfolio-level risk limits (10% max heat)
  - Per-strategy risk allocation
  - Circuit breakers for extreme conditions
  
- [x] ✅ **Sentiment Analysis**
  - FinBERT sentiment analysis for signal filtering
  - Confidence boost/penalty based on news sentiment
  - Integrated into StrategyOrchestrator

#### 1.4 Testing & Deployment ✅ COMPLETE
- [x] ✅ Production deployment (CT 100 primary, CT 101 standby)
- [x] ✅ All 3 strategies running simultaneously
- [x] ✅ 14 open positions with strategy attribution
- [x] ✅ Live P&L tracking: $1,785.63 (as of Feb 27, 6:41 AM)
- [x] ✅ Dashboard showing combined and per-bot metrics
- [ ] ⏳ **Final Integration:** Wire StrategyPerformanceTracker to bot trade execution
- [ ] ⏳ Unit tests for each strategy (deferred to Phase 5)

**Deliverable:** ✅ Bot runs 3 strategies independently with allocated capital, ML regime detection, and performance tracking infrastructure

---

### **PHASE 1.5: Critical Safety Features** (Week 3) - BEFORE LIVE TRADING
**Goal:** Make system safe for real money - capital protection first

**Timeline:** 5-7 days  
**Effort:** ~24 hours total  
**Portfolio:** $2600 initial ($1300 equity, $1300 crypto)  
**Risk Tolerance:** LOW - Cannot afford to lose capital due to app failures

#### 1.5.1 Emergency Kill Switch (2 hours) - HIGHEST PRIORITY ✅ COMPLETE
- [x] ✅ **Redis-based emergency stop flag**
  - Check flag every cycle: `bot:{bot_name}:emergency_stop`
  - If true → close all positions at market, stop trading
  - Trigger remotely: `redis-cli SET bot:quantshift-equity:emergency_stop true`
  - Added to main bot loop in `run_bot_v3.py` (line 852-856)
  - **Implementation:** `_check_emergency_stop()` method checks flag every second
  
- [x] ✅ **Emergency position closure**
  - Close all positions immediately at market price
  - Log all emergency closures with reason
  - Database status updated to EMERGENCY_STOPPED
  - Prometheus metric: `quantshift_emergency_stops_total` implemented
  - **Implementation:** `_execute_emergency_stop()` method (line 463-558)
  - **Documentation:** `docs/EMERGENCY-STOP-RUNBOOK.md` created
  - **Status:** Ready for testing on standby container

#### 1.5.2 Bracket Orders (4 hours) - HIGHEST PRIORITY
- [ ] **Atomic entry + stop-loss + take-profit**
  - Replace current 3-step process (entry, wait, SL, TP)
  - Use `OrderClass.BRACKET` for single atomic operation
  - Stop-loss: 3% below entry (broker-enforced)
  - Take-profit: 5% above entry (1.67:1 reward-risk)
  - **Critical:** Position protected even if bot crashes after order submission
  
- [ ] **Update AlpacaExecutor**
  - Modify `execute_signal()` to use bracket orders
  - Calculate SL/TP from signal or defaults
  - Log max loss % and max gain % per trade
  - Verify orders exist on Alpaca after submission
  
- [ ] **Update CoinbaseExecutor**
  - Implement bracket order equivalent for Coinbase
  - Use existing `_place_stop_loss_order()` and `_place_take_profit_order()`
  - Ensure atomic submission where possible

#### 1.5.3 Hard Position Limits (2 hours) - HIGHEST PRIORITY
- [ ] **Create PositionLimits class** (code-enforced, not config)
  - `MAX_POSITION_PCT = 0.10` (10% max per position)
  - `MAX_POSITIONS = 5` (max 5 positions total)
  - `MAX_DAILY_LOSS_PCT = 0.03` (3% daily loss limit)
  - `MAX_TOTAL_RISK_PCT = 0.15` (15% total portfolio risk)
  - `MIN_POSITION_VALUE = 100` (minimum $100 per position)
  
- [ ] **Validation in executors**
  - Add `validate_position()` to AlpacaExecutor and CoinbaseExecutor
  - Reject trades that violate limits
  - Log all rejections with reason
  - Prometheus metric: `quantshift_position_rejections_total{reason}`

#### 1.5.4 Position Recovery on Startup (3 hours) - ✅ COMPLETE
- [x] **Sync positions from broker to database**
  - Get actual positions from broker (Alpaca/Coinbase)
  - Compare to database positions
  - Find orphaned positions (in broker, not DB) → add to DB
  - Find ghost positions (in DB, not broker) → remove from DB
  - Log all discrepancies with counts
  
- [x] **Add to bot startup sequence**
  - Run `recover_positions_on_startup()` before main loop
  - Verify database matches broker reality
  - Alert if significant discrepancies found

#### 1.5.5 Graceful Strategy Failure Handling (3 hours) - ✅ COMPLETE
- [x] **Failure isolation per strategy**
  - Wrap each strategy execution in try/except
  - Track consecutive failures per strategy
  - Disable strategy after 3 consecutive failures
  - Other strategies continue running
  - Return empty signals on failure (don't crash)
  
- [x] **Strategy health tracking**
  - `strategy_failures` counter per strategy
  - `disabled_strategies` set
  - Log strategy recovery when failures reset
  - Prometheus metric: `quantshift_strategy_failures_total{strategy}`

#### 1.5.6 Fix Crypto Bot Not Trading (4 hours) - ✅ COMPLETE
- [x] **Diagnose why crypto bot has zero positions**
  - Check if signals being generated
  - Check if risk manager filtering all signals
  - Check Coinbase API connectivity
  - Check position size calculations
  - Review logs for errors
  
- [x] **Fix identified issues**
  - Converted from futures to spot trading
  - Fixed account/position fetching for spot
  - Added detailed logging to CoinbaseExecutor
  - Added fallback to simulated capital

#### 1.5.7 Atomic Performance Tracking (2 hours) - ✅ COMPLETE
- [x] **Use database transactions**
  - Wrap position sync in BEGIN/COMMIT transaction
  - Use `FOR UPDATE` to lock rows (prevent race conditions)
  - Rollback on any error
  - Prevent double-counting P&L if bot crashes mid-update

#### 1.5.8 Comprehensive Safety Testing (8 hours) - ✅ DOCUMENTATION COMPLETE
- [x] **Test bot crash scenarios**
  - Crash during entry → verify bracket order protects position
  - Crash during exit → verify P&L recorded correctly
  - Crash during sync → verify no data corruption
  
- [x] **Test failure scenarios**
  - Redis failure → verify graceful degradation
  - Database failure → verify bot continues trading
  - Strategy failure → verify other strategies continue
  - Emergency stop → verify all positions close
  
- [x] **Test limit enforcement**
  - Try 6th position → verify rejection
  - Try 15% position → verify rejection
  - Simulate 3% daily loss → verify trading stops
  
- [x] **Document test results**
  - Created comprehensive testing guide: docs/PHASE-1.5-SAFETY-TESTING.md
  - 24 detailed test scenarios documented
  - Ready for execution on STANDBY

#### 1.5.9 Paper Trading Validation (2-4 weeks) - 🔄 IN PROGRESS
- [x] ✅ **Deploy safety features to production** (March 9, 2026)
  - All Phase 1.5 features implemented
  - Running on CT 100 (primary) and CT 101 (standby)
  - Equity bot: $100K paper money
  - Crypto bot: $10K paper money
  - **Fixed critical safeguard issues:**
    - Position limit enforcement (hard BUY signal blocks when at max)
    - Crypto bot capital allocation (regime detection bug fixed)
    - Added comprehensive logging for debugging
  
- [ ] **Monitor daily for 4 clean weeks** (clock restarted 2026-10-13; crypto paper fills stay local)
  - Zero stuck positions (MUST PASS) - monitoring
  - Zero limit violations (MUST PASS) - enforcement is on
  - All bracket orders execute correctly (MUST PASS) - monitoring
  - Bot recovers from crashes (MUST PASS) - monitoring
  - Performance tracking accurate within 1% (MUST PASS) - monitoring
  - Crypto holds at least 5 positions (MUST PASS) - met on 2026-10-10 (8 positions)
  - Equity new buys stay blocked while leverage is above 1.0.

- [ ] **Success criteria**
  - If any must-pass item fails, fix it and restart the 4-week clock
  - Live money (1.5.10) starts only after 4 consecutive clean weeks
  - **Current status:** the 2026-12-18 clock is open through about 2027-01-15. Score expectancy after costs, profit factor at least 1.3, and drawdown under 15%. Win rate is diagnostic. Only closes from the washout, the volatility break, and Kraken's band snap count.

#### 1.5.10 Gradual Live Deployment (6-8 weeks) - AFTER PAPER VALIDATION
- [ ] **Week 1-2: $200 live** ($100 equity, $100 crypto)
  - Test with money you can afford to lose completely
  - Monitor 2x per day
  - Verify bracket orders active on all positions
  - Success: No stuck positions, no limit violations
  
- [ ] **Week 3-4: $500 live** ($250 equity, $250 crypto)
  - Prerequisites: Week 1-2 successful
  - Monitor 1x per day
  - Compare to paper trading performance
  
- [ ] **Week 5-6: $1000 live** ($500 equity, $500 crypto)
  - Prerequisites: Week 3-4 successful
  - Weekly performance review
  
- [ ] **Week 7-8: $2000 live** ($1000 equity, $1000 crypto)
  - Prerequisites: Week 5-6 successful
  - Ready for full deployment
  
- [ ] **Week 9+: Full $2600 live** ($1300 equity, $1300 crypto)
  - Prerequisites: All previous phases successful
  - High confidence in system
  - Add new capital slowly ($100-500 at a time)
  - Wait 1-2 weeks after deposit before deploying

**Deliverable:** Bulletproof system safe for real money, proven through paper trading and gradual deployment

**Risk Budget (Conservative & Balanced):**
- Max position size: 10% ($260)
- Max positions: 5
- Max daily loss: 3% ($78)
- Max total risk: 15% ($390)
- Stop-loss per trade: 3% (broker-enforced)
- Take-profit per trade: 5% (1.67:1 reward-risk)

**Expected Outcomes:**
- Worst case (all 5 positions hit stop): -15% ($390 loss)
- Bad day (3% daily loss limit): -3% ($78 loss)
- Single bad trade: -3% of position (~$8-26 loss)
- With 57% win rate: Expected monthly return 2-5%

---

### **PHASE 2: Market Regime Detection** (Week 3) ✅ COMPLETE (Feb 21, 2026)
**Goal:** Detect market conditions and adapt strategy allocation dynamically

**Note:** This phase was completed ahead of schedule during Phase 0.8 ML integration work.

#### 2.1 ML Regime Classifier ✅ COMPLETE
- [x] ✅ **MLRegimeClassifier class**
  - File: `packages/core/src/quantshift_core/ml_regime_classifier.py`
  - RandomForest classifier with 91.7% accuracy
  - 5-fold cross-validation: 93.3% ± 2.4%
  - Features: ATR ratio, SMA slopes, MACD, RSI, volume
  - Training script: `apps/bots/equity/train_ml_regime_classifier.py`
  - **Status:** Active in production, integrated into StrategyOrchestrator
  
- [x] ✅ **Regime types classified:**
  - Bull Trending
  - Bear Trending  
  - High Volatility
  - Low Volatility
  - Range-Bound
  
- [x] ✅ **Regime transition logic**
  - Smoothing to prevent rapid regime switching
  - Confidence thresholds for regime changes
  - Historical regime tracking

#### 2.2 Regime-Based Adaptation ✅ COMPLETE
- [x] ✅ **Dynamic strategy allocation**
  - Integrated into StrategyOrchestrator
  - Adjusts capital allocation based on detected regime
  - Risk multipliers applied per regime
  - Configuration: `config/equity_config.yaml` (`use_ml_regime: true`)
  
- [x] ✅ **Position sizing by regime**
  - Risk multipliers applied automatically
  - Regime metadata stored in signal metadata
  - Original position size preserved for tracking
  
- [ ] ⏳ **Dashboard regime indicator** - FUTURE ENHANCEMENT
  - Show current regime on dashboard
  - Show regime history (last 30 days)
  - Regime transition timeline visualization

#### 2.3 Automated Retraining ✅ COMPLETE
- [x] ✅ **Weekly retraining schedule**
  - Cron job: Sundays 2 AM UTC
  - Script: `/opt/quantshift/scripts/retrain_ml_models.sh`
  - Includes regime classifier + RL position sizer
  - Model versioning (keep last 3 versions)
  - Automatic rollback if performance degrades

**Deliverable:** ✅ Bot automatically adjusts strategy allocation based on ML-detected market regime

---

### **PHASE 3: Advanced Risk Management** (Week 4) ✅ PARTIALLY COMPLETE
**Goal:** Portfolio-level risk controls that prevent catastrophic losses

#### 3.1 Portfolio Heat Tracking ✅ COMPLETE
- [x] ✅ **RiskManager class**
  - File: `packages/core/src/quantshift_core/risk_manager.py`
  - Tracks total portfolio risk exposure
  - Max 10% total risk (configurable via `max_portfolio_heat`)
  - Integrated into StrategyOrchestrator
  - Configuration: `config/equity_config.yaml` (`use_risk_management: true`)
  - **Status:** Active in production
  
- [x] ✅ **Position risk calculation**
  - Risk per position calculated from stop loss distance
  - Total risk = sum of all open position risks
  - Blocks new trades if total risk > limit
  - Circuit breaker status tracking

#### 3.2 Correlation & Concentration Limits ⏳ PARTIAL
- [x] ✅ **Correlation monitoring**
  - Max position correlation: 0.7 (configurable)
  - Implemented in RiskManager
  - **Status:** Active in production
  
- [x] ✅ **Sector exposure limits**
  - Max 30% of portfolio in any sector (configurable)
  - Sector mapping implemented
  - Blocks trades that exceed sector limit
  - **Status:** Active in production

#### 3.3 Circuit Breakers ✅ COMPLETE
- [x] ✅ **Daily loss limit**
  - Configurable daily loss limit (default: 5%)
  - Circuit breaker status: NORMAL, WARNING, BREAKER_TRIPPED
  - Implemented in RiskManager
  - **Status:** Active in production
  
- [x] ✅ **Drawdown circuit breaker**
  - Max drawdown limit (default: 15%)
  - Position size reduction at warning levels
  - Circuit breaker tracking
  - **Status:** Active in production
  
- [ ] ⏳ **Email alerts** - FUTURE ENHANCEMENT
  - Email notification on circuit breaker trip
  - Admin UI manual restart capability
  - Recovery plan documentation

#### 3.4 Kelly Criterion Position Sizing ✅ COMPLETE
- [x] ✅ **Implement fractional Kelly**
  - Kelly % = (Win Rate × Avg Win - (1 - Win Rate) × Avg Loss) / Avg Win
  - Use 25% Kelly for safety (0.25 × Kelly %)
  - Recalculate based on last 30 trades
  - File: `packages/core/src/quantshift_core/kelly_position_sizer.py`
  - **Status:** Implemented, disabled by default (requires 20+ trades)
  
- [x] ✅ **Fallback to fixed fractional if insufficient data**
  - Minimum 20 trades required for Kelly calculation
  - Automatic fallback to 1% risk if < 20 trades
  - Graceful error handling and logging
  
- [x] ✅ **RiskManager integration**
  - `calculate_kelly_position_size()` method
  - `get_kelly_stats()` for monitoring
  - Database integration for trade history
  - Configuration: `use_kelly_sizing: false` (enable after 20+ trades)

**Deliverable:** ✅ Bot has institutional-grade risk controls with circuit breakers, correlation limits, sector exposure management, and optional Kelly Criterion position sizing

---

### **PHASE 4: Adaptive Optimization + ML Learning** ✅ MOSTLY COMPLETE
**Goal:** Self-optimizing parameters with AI/ML learning capabilities

#### 4.1 Traditional Walk-Forward Optimization ✅ COMPLETE
- [x] ✅ Create `ParameterOptimizer` class
  - Monthly re-optimization of strategy parameters
  - Train on last 6 months, test on next month
  - Grid search over parameter ranges
  - File: `packages/core/src/quantshift_core/parameter_optimizer.py`
  
- [x] ✅ Parameter ranges per strategy
  - Configurable parameter ranges for each strategy
  - Grid search over all combinations
  - Supports any strategy parameters
  
- [x] ✅ Optimization metrics
  - Optimize for Sharpe ratio (not just return)
  - Penalize high drawdown (>20% gets 50% penalty)
  - Require minimum 10 trades in test period
  - Validation on out-of-sample test data

#### 4.2 ML-Based Regime Classifier ✅ COMPLETE
- [x] ✅ Create `MLRegimeClassifier` using scikit-learn
  - **Features:** SMA slope (20/50/200), ATR ratio, volume, RSI, MACD
  - **Labels:** Bull, Bear, High Vol Choppy, Low Vol Range, Crisis
  - **Model:** RandomForestClassifier (100 trees, max_depth=10)
  - Train on 2 years of SPY historical data
  - File: `packages/core/src/quantshift_core/ml_regime_classifier.py`
  - **Status:** Deployed with 91.7% accuracy
  
- [x] ✅ Feature engineering
  - Rolling 20/50/200 day SMA slopes
  - ATR ratios (20d/100d)
  - Volume ratios vs 20-day average
  - RSI, MACD, price vs SMA positioning
  
- [x] ✅ Model validation
  - 80/20 train/test split
  - Cross-validation (5-fold)
  - Achieved 91.7% accuracy (exceeds 75% target)
  - Feature importance tracking
  
- [x] ✅ Integration
  - Drop-in replacement for `MarketRegimeDetector`
  - Integrated in `StrategyOrchestrator`
  - Save model to `/opt/quantshift/models/regime_classifier.pkl`
  - Auto-retraining every 30 days
  - Fallback to rule-based if model unavailable

#### 4.3 Strategy Performance Monitoring ✅ COMPLETE
- [x] ✅ Rolling 30-day metrics per strategy
  - Win rate, Sharpe ratio tracking
  - Configurable lookback period
  - File: `StrategyPerformanceMonitor` in `parameter_optimizer.py`
  
- [x] ✅ Auto-disable underperforming strategies
  - Disable if win rate < 40% for 30 days
  - Disable if Sharpe < 0.5 for 30 days
  - Minimum 10 trades required for evaluation
  - Returns recommendation with detailed reasoning
  
- [ ] ⏳ ML model performance tracking (PENDING)
  - Track regime prediction accuracy in production
  - Compare ML vs rule-based regime detection
  - A/B test: 50% capital on ML, 50% on rules
  - **Status:** Needs dashboard integration

#### 4.4 Integration and Automation ✅ COMPLETE
- [x] ✅ ML regime classifier integrated in StrategyOrchestrator
- [x] ✅ Regime changes stored in Redis for dashboard
- [x] ✅ Regime history stored in database
- [x] ✅ Automated parameter re-optimization (monthly)
  - File: `optimization_scheduler.py`
  - Tracks optimization history
  - Applies optimal parameters automatically
- [x] ✅ Automated strategy enable/disable based on performance
  - File: `strategy_automation_manager.py`
  - Auto-disable if win rate < 40% or Sharpe < 0.5
  - Re-enable when performance improves
  - Admin manual override support
- [x] ✅ Regime prediction accuracy tracking
  - File: `regime_accuracy_tracker.py`
  - Validates ML vs rule-based predictions
  - Tracks accuracy over time
  - Generates recommendations
- [ ] ⏳ Dashboard UI for optimization results (Phase 5)
- [ ] ⏳ Admin controls UI for manual parameter updates (Phase 5)

**Deliverable:** ✅ Bot has ML regime prediction (91.7% accuracy) + parameter optimization framework + full automation (disabled by default). ⏳ Dashboard UI pending in Phase 5.

---

### **PHASE 5: Dashboard & Monitoring** (Week 6)
**Goal:** Real-time visibility into bot performance and health

#### 5.1 Trading Pages Enhancement ✅ COMPLETE
- [x] ✅ Trades page — DONE (bot filter tabs, exit reasons)
- [x] ✅ Positions page — DONE (bot badges, smart qty formatting)
- [x] ✅ Performance page — DONE (dark theme, bot filters)
- [x] ✅ Add regime indicator to Dashboard
  - Current regime badge (bull/bear/high vol/low vol/crisis)
  - ML vs rule-based detection method
  - Confidence score and risk multiplier
  - Strategy allocation breakdown with visual bars
  - File: `components/dashboard/RegimeIndicator.tsx`
- [x] ✅ Add Kelly Criterion stats to Risk page
  - Kelly percentage and fractional Kelly display
  - Trade history progress (need 20+ trades)
  - Win rate, avg win/loss statistics
  - Enabled/disabled status indicators
  - File: `components/dashboard/KellyStatsCard.tsx`
- [x] ✅ Add strategy breakdown to Performance page
  - P&L per strategy (Bollinger, RSI, Breakout)
  - Win rate per strategy
  - Profit factor and Sharpe ratio per strategy
  - Already implemented in existing Performance page

#### 5.2 Optimization Monitoring Dashboard ✅ COMPLETE
- [x] ✅ Optimization Monitoring Page (`/optimization`)
  - Parameter optimization history table
  - ML vs rule-based regime accuracy comparison
  - Strategy auto-enable/disable status tracking
  - File: `app/(protected)/optimization/page.tsx`
- [x] ✅ API Endpoints
  - `/api/bot/optimization-history` - Parameter optimization records
  - `/api/bot/regime-accuracy` - ML vs rule-based comparison
  - `/api/bot/strategy-status` - Strategy enable/disable tracking
- [x] ✅ Features Implemented
  - Visual regime accuracy comparison (ML: 91.7%, Rule: 78.3%)
  - Strategy status with performance metrics
  - Optimization improvement tracking
  - Applied vs pending parameter changes
  - High confidence prediction accuracy display

**Deliverable:** ✅ Complete dashboard visibility into Phase 4 automation features. Users can monitor regime detection, Kelly Criterion, parameter optimization, and strategy performance.

#### 5.2 Real-Time Monitoring Dashboard (3 days)
- [ ] **Bot Health Section**
  - Last heartbeat timestamp
  - Uptime percentage
  - Error count (24h)
  - Current regime + active strategies
  - Portfolio heat gauge
  - Correlation warnings
  
- [ ] **Strategy Performance Section**
  - P&L per strategy (today, week, month, all-time)
  - Win rate per strategy
  - Sharpe ratio per strategy
  - Active positions per strategy
  - Strategy status (active/disabled/paused)
  
- [ ] **Risk Metrics Section**
  - Current portfolio heat (% of max)
  - Max drawdown from peak
  - Distance to circuit breakers (visual gauge)
  - Daily P&L vs daily loss limit
  - Open position count vs max positions
  
- [ ] **Market Regime Section**
  - Current regime with confidence score
  - Trend indicator (50-day SMA slope)
  - Volatility indicator (ATR ratio)
  - Market breadth (% stocks above 200-day MA)
  - VIX level

#### 5.3 Admin Control Center (3 days)
- [ ] **Settings Page**
  - Email configuration (Gmail + custom SMTP)
  - Platform settings (name, version)
  - Notification preferences
  - Test email functionality
  - Save/load from database
  
- [ ] **Session Management**
  - Active sessions list
  - User activity tracking
  - Session termination
  - IP address + user agent display
  - Last activity timestamps
  
- [ ] **Audit Logs Viewer**
  - System activity log
  - Filterable by user/action/date
  - Searchable
  - Exportable to CSV
  - Actions: login/logout, settings changes, trades, etc.

#### 5.4 Alerting System (2 days)
- [ ] **Email Alerts**
  - Circuit breaker triggered
  - Strategy disabled due to poor performance
  - Regime change detected
  - Daily P&L summary (configurable time)
  - Weekly performance report
  - Bot crash/restart
  - API connection failures
  
- [ ] **Alert Configuration UI**
  - Enable/disable alert types
  - Set alert thresholds
  - Add email recipients
  - Alert frequency settings
  - Test alert functionality

#### 5.5 System Operations (2 days)
- [ ] **Health Monitor Dashboard**
  - Database connection status + latency
  - API response times
  - Memory usage
  - CPU usage
  - Disk space
  - Bot service status
  
- [ ] **API Status Dashboard**
  - Endpoint health monitoring
  - Response time tracking
  - Error rate monitoring
  - Uptime statistics
  - External API status (Alpaca, Yahoo Finance)
  
- [ ] **Bot Controls**
  - Start/stop bot from UI
  - Restart bot
  - Emergency kill switch
  - Manual trade execution (admin only)
  - Position force-close (admin only)

**Deliverable:** Full visibility into bot operations, proactive alerts, admin control center

---

### **PHASE 6: Sentiment Analysis Integration** (Week 7)
**Goal:** Add news/social sentiment as signal filter and risk indicator

#### 6.1 Sentiment Data Pipeline (2 days)
- [ ] Create `SentimentAnalyzer` class
  - **News API:** NewsAPI.org or Alpha Vantage
  - **Social:** Twitter/X API (optional)
  - **Model:** FinBERT (pre-trained financial sentiment)
  
- [ ] Data collection
  - Fetch news for traded symbols (SPY, QQQ, etc.)
  - Analyze sentiment: Positive, Negative, Neutral
  - Calculate sentiment score (-1 to +1)
  - Store in `sentiment_data` table
  
- [ ] Real-time sentiment updates
  - Fetch news every 15 minutes
  - Cache results to avoid API limits
  - Track sentiment changes over time

#### 6.2 Sentiment-Based Signal Filtering (2 days)
- [ ] Signal enhancement rules
  - **Block BUY** if sentiment < -0.3 (very negative)
  - **Boost confidence** if sentiment aligns with signal
  - **Reduce position size** if sentiment conflicts
  
- [ ] Sentiment-regime interaction
  - Crisis regime + negative sentiment = halt trading
  - Bull regime + positive sentiment = increase allocation
  - Track sentiment accuracy vs actual price moves
  
- [ ] Dashboard integration
  - Show current sentiment for each symbol
  - Sentiment history chart (7-day trend)
  - Sentiment vs price correlation

#### 6.3 Sentiment Model Validation (1 day)
- [ ] Backtest with sentiment data
  - Compare returns with vs without sentiment filter
  - Measure false positive reduction
  - Validate sentiment improves Sharpe ratio
  
- [ ] A/B testing framework
  - 50% capital uses sentiment, 50% doesn't
  - Track performance difference
  - Deploy full sentiment if improvement > 5%

**Deliverable:** Bot uses AI sentiment analysis to filter bad trades and boost good ones

---

### **PHASE 7: Deep Reinforcement Learning Agent** (Week 8-10)
**Goal:** AI agent learns optimal position sizing and trade timing

#### 7.1 RL Environment Setup (3 days)
- [ ] Create `TradingEnvironment` (OpenAI Gym compatible)
  - **State:** Price, volume, indicators, positions, account balance
  - **Actions:** Buy (size 0-100%), Sell (size 0-100%), Hold
  - **Reward:** Sharpe ratio over rolling 30-day window
  
- [ ] Environment features
  - Historical price data (OHLCV)
  - Technical indicators (RSI, MACD, BB)
  - Current regime (from ML classifier)
  - Current sentiment score
  - Portfolio state (positions, P&L, risk)
  
- [ ] Reward shaping
  - Positive reward for profitable trades
  - Penalty for drawdown
  - Bonus for high Sharpe ratio
  - Penalty for excessive trading (transaction costs)

#### 7.2 RL Agent Training (5 days)
- [ ] Model selection: **PPO** (Proximal Policy Optimization)
  - Library: Stable-Baselines3
  - Proven for trading applications
  - Handles continuous action spaces
  
- [ ] Training pipeline
  - Train on 2 years of SPY historical data
  - Validate on 6 months of held-out data
  - Hyperparameter tuning (learning rate, batch size, etc.)
  - Track training metrics (reward, episode length, loss)
  
- [ ] Model checkpointing
  - Save best model based on validation Sharpe
  - Version models by date
  - Store in `/opt/quantshift/models/rl_agent_v{date}.zip`

#### 7.3 RL Agent Integration (3 days)
- [ ] Create `RLPositionSizer` class
  - Load trained RL model
  - Use for position sizing decisions
  - Override traditional position sizing
  
- [ ] Hybrid approach (safety first)
  - Traditional strategies generate signals
  - RL agent decides position size
  - Risk manager validates final decision
  - Fallback to fixed sizing if RL fails
  
- [ ] Paper trading validation
  - Run RL agent in paper trading for 2 weeks
  - Compare to traditional position sizing
  - Deploy to live if Sharpe improves by >10%
  
- [ ] Continuous learning
  - Retrain RL agent monthly with new data
  - Track performance degradation
  - Auto-rollback if performance drops

#### 7.4 RL Monitoring & Explainability (2 days)
- [ ] RL metrics dashboard
  - Current policy performance
  - Action distribution (buy/sell/hold %)
  - Average position sizes by regime
  - Reward trends over time
  
- [ ] Explainability tools
  - SHAP values for action decisions
  - Feature importance visualization
  - Action heatmaps by market condition
  - Confidence scores per decision
  
- [ ] Safety controls
  - Max position size limits (RL can't exceed)
  - Emergency override (admin can disable RL)
  - Automatic fallback if RL behaves erratically

**Deliverable:** Deep RL agent optimizes position sizing, learns from market continuously

---

### **PHASE 8: Production Validation & Go-Live** (Week 11-12)
**Goal:** Comprehensive testing before live trading decision

#### 8.1 Integration Testing (3 days)
- [ ] Test all strategies simultaneously
- [ ] Test regime transitions (rule-based + ML)
- [ ] Test circuit breakers (simulate losses)
- [ ] Test correlation limits
- [ ] Test parameter optimization
- [ ] Test sentiment filtering
- [ ] Test RL agent position sizing
- [ ] Stress test with volatile market data

#### 8.2 Performance Validation (5 days)
- [ ] Run full system in paper trading for 2 weeks
- [ ] Verify all strategies generating signals
- [ ] Verify ML regime detection working correctly
- [ ] Verify sentiment analysis filtering bad trades
- [ ] Verify RL agent position sizing
- [ ] Verify risk limits enforced
- [ ] Compare paper results to backtest expectations

#### 8.3 Go-Live Checklist (2 days)
- [ ] All phases 1-7 complete and tested
- [ ] Paper trading shows positive results (Sharpe > 1.5)
- [ ] All circuit breakers tested
- [ ] Monitoring and alerting working
- [ ] Emergency kill switch tested
- [ ] ML models validated and performing
- [ ] RL agent outperforming traditional sizing
- [ ] Alpaca live API credentials configured
- [ ] Final review and approval

**Deliverable:** Production-ready system, decision to go live or continue paper trading

---

## 📋 Current backlog

Only items that are still open. Completed phases above stay as history. Duplicate lists that described multi-strategy, regime detection, and the Coinbase bot as unbuilt were removed on 2026-10-10.

### Open now — paper window
- [x] v1 paper window retired incomplete on 2026-12-23 when v1 was parked. Do not score it as a live-capital gate.
- [ ] Score the 2026-12-18 paper window on expectancy after costs. Do not start live capital until this one passes. Closes land on the trade row for equity, Coinbase, and Kraken.
- [x] Learning loop: contest code is on CT100 (`2b66857`). It journals the seven older strategies plus the washout and the volatility break and scores real closes. Shadows do not send orders. Risk caps stay. The paper clock stays on 2026-11-06. Loaded 2026-11-24.
- [ ] Watch whether Coinbase opens a washout or a volatility-break trade. The missing hourly or daily frame was fixed in v1.18.6. None has filled since. Score Kraken's band snap on its own.
- [x] Standby can start Kraken. Failover runs only when equity, Coinbase, and Kraken are all quiet (v1.18.7).
- [ ] Leave the Kraken paper book alone. Cash was $5,002 on 2026-11-30. Kraken Sprint was $4,897 after about −$103 of closed trades. The sprint gap was not diagnosed.
- [ ] Score that window before any Phase 1.5.10 live capital

### Open later — before live capital
- [x] The dashboard reports an estimated fill cost beside the result. It is not taken from the account.
- [ ] Put the spread and the commission inside the paper fill before live capital. That changes cash and which trades survive, so it waits until this window ends.

### Open later — after the paper window
- [ ] Email when a circuit breaker trips
- [ ] Turn Kelly sizing on after 20 trades (`use_kelly_sizing` is false)
- [ ] Sentiment charts, news feed, and per-position badges (scoring is already on)
- [x] Invitation verification email is sent on accept
- [x] A failed news fetch no longer scores sample headlines
- [ ] Coinbase product list can hang on the bot hosts until they pull `0c0effa`. That commit times out at 5 seconds and uses the fixed list.
- [ ] WebSocket quotes and daily email reports. Dashboard sparklines shipped on blue STANDBY in `0c0effa` (display only).
- [ ] Price-direction models, including LSTM. Not during this paper window.

### Already running
- Equity, Coinbase, and Kraken run the washout and the volatility break. Equity is long only and decides once per finished day. Kraken also keeps the 15-minute band snap, and stands the snap down when the hourly bar breaks out
- Coinbase long only, cap 12. Kraken may short, cap 8, no leverage
- Regime detection, sentiment scoring, and trailing stops
- Portfolio heat, correlation and sector limits, daily loss limit, and the drawdown breaker
- Public site v1.21.0 (`24ff50d`) on green. Blue standby matches. CT100 on prox2 is the only bot host, and it starts on boot. CT101 stays stopped.

## 🐛 Known Bugs

### Critical (Fix Immediately)
- None. Equity stops are stored. Do not treat the 2026-10-13 null-stop note as open.

### Non-Critical (Backlog)

#### Bug: Coinbase `get_products()` API hangs indefinitely
- **Severity:** Medium (workaround in place)
- **Impact:** Cannot dynamically fetch crypto symbols from Coinbase API
- **Workaround:** Using curated top-50 crypto list (same symbols API would return)
- **Root Cause:** Coinbase REST client `get_products()` call hangs, no timeout support
- **Fix Plan (Phase 2):** 
  - Evaluate alternative: CoinGecko API for crypto symbol ranking
  - Or: Implement proper async/timeout wrapper for Coinbase API
  - Or: Use different Coinbase endpoint with better reliability
- **Tracked in:** D-QS-013
- **Date Identified:** 2026-02-25

---

## 💡 User Feedback & Feature Requests

### From Users
- [x] Show an estimated fill cost beside the paper result, and leave that cost out of the account until this window ends. Shipped in v1.18.5. Date: 2026-10-20
- [x] Coinbase and Kraken should not use the same crypto book. Coinbase stays long only on the washout and the volatility break. Kraken keeps the 15-minute band snap. Do not shorten that bar, and do not build a day-trading book. Date: 2026-10-20
- [x] Crypto and Kraken should trade more like a volatile market, using the Trade Confident tools, and should be busier than the daily washout alone. Added the volatility break. Caps are 12 and 8. Date: 2026-10-16
- [x] Restart the paper window and reset simulated cash. Crypto and Kraken start at configured capital. Alpaca paper balance stays at the broker. Date: 2026-10-13
- [x] Crypto simulation must sell fractional sizes, and trailing stops must be able to exit. Date: 2026-10-13
- [x] Additional trading metrics (average win, average loss, expectancy, payoff) on the Performance page. Display only. `0c0effa` on blue STANDBY. Date: 2026-10-27
- [x] Historical performance tracking as a closed-trade sparkline. Display only. Estimated fill cost stays beside the result. `0c0effa`. Date: 2026-10-27

### From App (Observations)
- Dashboard cards well-received — positive feedback on v1.4.0 statistics cards
- Session management working well — max 3 sessions preventing session bloat

---

## 🗺️ Roadmap (Strategic)

### Now — through the paper window
- [ ] Score the 2026-12-18 paper window. Live capital waits on that score.
- [ ] The AI house book trades its own paper beside the rule books. It does not spend house cash or send broker orders. Equity is capped at two new names a day and decides after the close. Crypto opens at most two names a bar and holds at least an hour (D-QS-037). v1.24.1 is LIVE on green (`9fa1103`). Blue is synced. The fallback after a scored journal is `grok-4.7` (D-QS-033, D-QS-036).
- [x] `quantshift.io` registrar transfer from Namecheap to Cloudflare completed. DNS and registrar are on Cloudigan Lab. Date: 2026-12-22
- [ ] Equity new buys stay blocked while leverage is above the cash cap.

### After four clean weeks
- [ ] Phase 1.5.10 gradual live capital, starting at $200
- [ ] Circuit-breaker email, Kelly after 20 trades, and sentiment charts

### Later
- [ ] Streaming quotes, sparklines, and email reports
- [ ] Price-direction models
- [ ] Options, extra data sources, and a mobile app

---

## 🚦 Production Trading Checklist (Live Money Gate)

Phase 1.5.10 does not start until the paper window passes.

### Still required
- [ ] 4 clean weeks from 2026-12-18, including at least 10 closed trades across equity, Coinbase, and Kraken from the washout, the volatility break, and the band snap, positive expectancy after costs, profit factor at least 1.3, drawdown under 15%, and no critical bug in that window. Win rate is diagnostic.
- [ ] Emergency kill switch tested on purpose
- [ ] Alpaca live credentials configured and tested
- [ ] Circuit-breaker email in place

### Already in place
- [x] Portfolio heat, drawdown breaker, and daily loss limit
- [x] Kelly sizer implemented and left off until 20 trades
- [x] Trades, positions, and bot status on the dashboard
- [x] Equity, crypto, and Kraken bots running in paper mode

---

## 📝 Deferred Items

**Items explicitly deferred with rationale:**

- **Help documentation pages** — Deferred until feature set stabilizes. Current help page is functional. (2026-02-18)

> **Homelab infrastructure backlog** has been moved to the control plane: `_cloudy-ops/docs/infrastructure/homelab-backlog.md` and is tracked in the homelab-nexus repo.

---

## ✅ Recently Completed (Last 30 Days)

- [x] QS-07 Command on STANDBY GREEN CT210 (`007fdce`). LIVE stays BLUE CT209 on v2.0.0. Date: 2026-12-24
- [x] v2.0.0 LIVE on blue CT209 (`3b3ffdb`). QS-05, QS-06, and the Labs release gate. Green synced. Date: 2026-12-24
- [x] QS-05 experiments done locally on `feature/v2-offline`. Uncommitted. Date: 2026-12-23
- [x] CT209 and CT210 serve Labs `58cf89b` on Next.js 16.5.3. node_exporter and Alloy are active. Date: 2026-12-23
- [x] CT209 and CT210 upgraded to Ubuntu 26.04.1 LTS and Node 26.15.1. `/labs` returned HTTP 200. Date: 2026-12-23
- [x] v1 parked and `quantshift.io` serves v2 on CT209/CT210. LIVE is CT210. Date: 2026-12-23
- [x] v2 live test site at `https://v2.quantshift.io` on CT209/CT210. Apex later moved to v2. Date: 2026-12-23
- [x] v1 frozen as tag `v1-final` (`9fa1103`) and branch `archive/v1` (`4c8f0de`). Date: 2026-12-23
- [x] `quantshift.io` registrar transfer completed. Registry shows Cloudflare, Inc. DNS zone is Active on Cloudigan Lab. Date: 2026-12-22
- [x] `quantshift.io` DNS is Active on Cloudflare Cloudigan Lab. Registrar transfer from Namecheap is pending. Date: 2026-12-21
- [x] v1.24.1 live on green (`9fa1103`). Slower AI crypto rails, after-close equity decision, quiet-hour reasons, and AI equity heartbeat. Blue synced. Date: 2026-12-20
- [x] v1.24.0 live on blue (`14cbd9c`). AI house book sits beside the rule books. Green synced. Next-pass rails on STANDBY (`ab4183a`). Date: 2026-12-20
- [x] v1.18.5 live on green (`09fccc5`). Estimated fill cost sits beside the paper result and is not taken from the account. Blue synced. Date: 2026-10-20
- [x] Coinbase left the 15-minute band snap. Kraken kept it and stands down when the hourly bar breaks out. Paper clock restarted 2026-10-19. Date: 2026-10-20
- [x] v1.17.0 live on green (`f452a35`). Crypto and Kraken can trade a volatility squeeze. Coinbase cap 12, Kraken cap 8. Blue synced. Date: 2026-10-16
- [x] v1.16.0. Crypto and Kraken use the daily washout setup. Equity kept its seven strategies. Date: 2026-10-16
- [x] v1.15.1. Crypto results stay with the strategy that opened them. Equity regime reading continues after the close. Date: 2026-10-15
- [x] Paper window restarted 2026-10-13. Crypto $10,000 and Kraken $5,000 simulated books cleared. Equity paper positions closed at the open. Commits `1f247ec`, `8ad01c1`. Date: 2026-10-13
- [x] Crypto fractional sells and stored paper stops. Kraken paper `execute_signal`. Equity buy block when leveraged or the position read is empty. Date: 2026-10-13
- [x] Regime page, drawdown shown as −1.27%, and Kraken row on optimization deployed to blue standby (`0a6d733`). Not switched live. Date: 2026-10-12
- [x] Phase 1: Modular Bot Architecture - COMPLETE - Date: 2026-02-27
- [x] Strategy Performance Tracking infrastructure complete - Date: 2026-02-27
- [x] Phase 1.5: Critical Safety Features added to implementation plan - Date: 2026-02-27
- [x] Architecture review and safety analysis complete - Date: 2026-02-27
- [x] Control plane governance policy established - Date: 2026-02-27
- [x] Modular bot architecture documentation created - Date: 2026-02-27
- [x] D-025 PM2 process naming compliance fixed — Blue: quantshift-blue, Green: quantshift-green - Date: 2026-02-19
- [x] MCP server config updated for QuantShift blue-green (correct IPs, containers, SSH) - Date: 2026-02-19
- [x] v1.4.0 deployed to production (Green, LIVE) - Date: 2026-02-19
- [x] STANDBY (Blue) synced with v1.4.0 - Date: 2026-02-19
- [x] Comprehensive E2E testing on STANDBY (81/81 tests passed) - Date: 2026-02-18
- [x] Version bump to v1.4.0 (Enhanced Dashboard Analytics) - Date: 2026-02-18
- [x] User-friendly release notes created - Date: 2026-02-18
- [x] /bump workflow validation and testing - Date: 2026-02-18
- [x] D-022 migration (single implementation plan standard) - Date: 2026-02-02
- [x] Document archival (6 historical planning docs) - Date: 2026-02-02
- [x] Governance sync (D-022 policy update) - Date: 2026-02-02
- [x] Dashboard statistics cards (Phase 1-3) - Date: 2026-01-30
- [x] Session management (max 3 per user) - Date: 2026-01-30
- [x] Admin stats API with JWT auth - Date: 2026-01-30
- [x] Trading metrics cards (Win Rate, Drawdown, Strategy) - Date: 2026-01-30
- [x] Trend indicator components - Date: 2026-01-30
- [x] Release notes 500 error fix - Date: 2026-01-30
- [x] LIVE/STANDBY indicator (v1.3.0) - Date: 2026-01-29
- [x] Blue-green deployment infrastructure - Date: 2026-01-26
- [x] HAProxy configuration and health checks - Date: 2026-01-26
- [x] Release notes system complete - Date: 2026-01-25
- [x] Monorepo restructure (apps/web/) - Date: 2026-01-25
- [x] Repository cleanup and archival - Date: 2026-01-25

---

## � BACKLOG & UPCOMING FEATURES

### Phase 1.5: Critical Safety Features ✅ COMPLETE (Mar 6, 2026)

#### Trailing Stop-Loss Implementation ✅ COMPLETE
- [x] ✅ Create PositionTracker class for high water mark tracking
- [x] ✅ Create TrailingStopManager for position monitoring
- [x] ✅ Database migration (6 new columns in positions table)
- [x] ✅ AlpacaExecutor integration (place_stop_order, cancel_order)
- [x] ✅ CoinbaseExecutor integration (stop_limit_stop_limit_gtc orders)
- [x] ✅ Bot loop integration with ATR calculation
- [x] ✅ Configuration added to equity_config.yaml and crypto_config.yaml
- [x] ✅ Database writer methods (update_position_trailing_stop)
- [x] ✅ Deployed to PRIMARY (CT 100) - both equity and crypto bots
- [x] ✅ Deployed to STANDBY (CT 101) - code ready for failover
- **Status:** Production deployed, tracking 5 positions (2 equity, 3 crypto)
- **Config:** Equity: 1% activation, 1.5×ATR trail | Crypto: 1.5% activation, 2.0×ATR trail
- **Files:** `position_tracker.py`, `trailing_stop_manager.py`, `add_trailing_stop_columns.sql`

### Phase 6: Dashboard Enhancements (Upcoming)

#### 6.1 Sentiment Visualization (4-6 hours) 📋 PLANNED
**Goal:** Add real-time sentiment analysis visualization to dashboard

**Backend (1 hour):**
- [ ] Create `/api/sentiment` endpoint - current sentiment scores
- [ ] Create `/api/news` endpoint - fetch news with sentiment
- [ ] Create `/api/sentiment/history` endpoint - historical sentiment
- [ ] Database table: `sentiment_history` (symbol, score, label, timestamp)

**Frontend Components (2 hours):**
- [ ] `SentimentGauge.tsx` - visual gauge with color-coded indicator
- [ ] `SentimentChart.tsx` - time-series chart with price overlay
- [ ] `NewsFeed.tsx` - scrollable news list with sentiment scores
- [ ] `SymbolSentiment.tsx` - per-symbol sentiment badges

**Integration (1 hour):**
- [ ] Add sentiment widget to dashboard page
- [ ] Add sentiment indicators to positions page
- [ ] Add sentiment to trade history

**News API Setup (30 min):**
- [ ] Sign up for NewsAPI.org (free tier: 100 req/day, paid: $449/month)
- [ ] Add API key to environment variables
- [ ] Configure rate limiting and caching (Redis)
- [ ] Test API integration

**Features:**
- Real-time sentiment gauges on dashboard
- Sentiment charts showing trends over time
- Per-position sentiment indicators
- News feed with sentiment scores
- Sentiment vs price correlation

**Status:** Scoring is live. Charts, the news feed, and per-position badges are not. Do not add them during the paper window if they change which trades are placed.

#### 6.2 Streaming News Feed Integration (included in 6.1)
- [ ] NewsAPI.org integration (recommended)
- [ ] Real-time financial news feed
- [ ] Automatic sentiment scoring via FinBERT
- [ ] Filter by symbol, source, date
- [ ] Auto-refresh every 5-15 minutes

**Alternative APIs:**
- Alpha Vantage: $49.99/month (financial-specific)
- Finnhub: $59.99/month (real-time financial news)

### Phase 7: Crypto Exchange Migration (1 week) � IN PROGRESS

#### 7.1 Kraken Integration for Shorting Capability ✅ DEVELOPMENT COMPLETE (Mar 6, 2026)
**Goal:** Enable margin trading and short positions on crypto

**Why Kraken:**
- ✅ Margin trading: Up to 5× leverage
- ✅ Perpetual futures: Up to 50× leverage
- ✅ US-compliant and regulated
- ✅ 40-57% lower fees than Coinbase (0.16%/0.26% vs 0.40%/0.60%)
- ✅ Excellent API for algo trading
- ✅ Advanced order types
- ✅ Better platform for algo trading than Coinbase

**Development Tasks:** ✅ COMPLETE
- [x] ✅ Create `KrakenExecutor` class (1 hour - DONE)
  - File: `packages/core/src/quantshift_core/executors/kraken_executor.py`
  - Margin trading methods: `place_margin_order()` with leverage support
  - Short position support: Both long and short via `side` parameter
  - Stop orders: `place_stop_order()` and `cancel_order()` methods
  - Position management: `close_position()`, `get_positions()`, `get_account()`
  - Margin monitoring: Margin level tracking, liquidation buffer
  - Market data: `get_market_data()` for OHLC data
  
- [x] ✅ Create `kraken_config.yaml` configuration (30 min - DONE)
  - Mean reversion strategies (RSI, Bollinger, Keltner) - optimal for shorts
  - Conservative risk limits for margin trading
  - Max leverage: 2.0x (configurable up to 5.0x)
  - Margin-specific controls:
    - Max margin usage: 70%
    - Liquidation buffer: 30%
    - Min margin level: 1.5x
    - Margin alert threshold: 2.0x
  - Trailing stops enabled (already implemented)
  - Regime detection enabled
  - Metrics port: 9202
  
- [x] ✅ Bot integration (30 min - DONE)
  - Added `_init_kraken_executor()` to `run_bot_v3.py`
  - Reads `KRAKEN_API_KEY` and `KRAKEN_API_SECRET` from environment
  - Fully integrated with existing bot framework
  - Supports all features: trailing stops, regime detection, risk management
  
- [x] ✅ Dependencies (5 min - DONE)
  - Added `krakenex==2.2.0` to `requirements.txt`

**Deployment Tasks:** ⏳ PENDING USER ACTION
- [ ] **Account Setup (2-3 hours - USER):**
  - Create Kraken account at https://www.kraken.com/
  - Complete KYC verification (ID + proof of address)
  - Enable margin trading (additional verification)
  - Generate API keys with trading permissions
  - Fund account with $5,000 (or start smaller for testing)
  
- [ ] **Installation (30 min - ME):**
  - Install krakenex on bot containers (CT 100, CT 101)
  - Add environment variables (KRAKEN_API_KEY, KRAKEN_API_SECRET)
  - Create systemd service (quantshift-kraken.service)
  - Pull latest code from GitHub
  
- [ ] **Testing on STANDBY (1-2 days - ME):**
  - Start bot on STANDBY (CT 101) with small capital
  - Monitor logs and verify functionality
  - Test scenarios: long position, short position, stop orders
  - Verify margin levels calculated correctly
  - Ensure no API errors or failures
  - Success criteria: 24-48 hours without crashes, 2-3 successful trades
  
- [ ] **Production Deployment (1 hour - ME):**
  - Deploy to PRIMARY (CT 100)
  - Verify all 3 bots running (equity, coinbase, kraken)
  - Monitor dashboard for all bots
  - Increase capital gradually (Week 1: $1k, Week 2: $2.5k, Week 3: $5k)

**Cost/Benefit:**
- Development: $0 (DONE - 1 hour actual vs 4-6 hours estimated)
- Fee savings: $720-1,020/month on $10k daily volume
- Capability: Shorting unlocked (strategic advantage in bear markets)

**Risk Mitigation:**
- Start with low leverage (2x default, max 3x recommended)
- Use trailing stops (already implemented and tested)
- Strict position limits (8% max per position for margin)
- Monitor margin levels continuously
- Emergency stop functionality (already implemented)
- Liquidation buffer: 30% safety margin

**Status:** The Kraken bot is already in service with equity and crypto. The account-setup checklist below is obsolete. Live margin and shorting are not part of the paper window.

**Files Created:**
- `packages/core/src/quantshift_core/executors/kraken_executor.py` (450 lines)
- `config/kraken_config.yaml` (200 lines)
- Updated: `apps/bots/run_bot_v3.py` (+38 lines)
- Updated: `requirements.txt` (+1 line)

**Alternatives Considered:**
- ❌ Binance.us: No margin/futures (removed 2023)
- ❌ Binance.com: Best globally but not US-accessible
- ❌ Coinbase: Current, but no shorting capability

**Next Steps:**
1. User creates Kraken account and completes KYC
2. User enables margin trading
3. User generates API keys
4. User funds account ($5,000 recommended, can start smaller)
5. User provides API keys → I install and deploy
6. Testing phase (1-2 days)
7. Production deployment

---

## �� Effort Sizing Guide

- **S (Small):** 1-4 hours - Quick fixes, minor tweaks
- **M (Medium):** 1-2 days - Standard features, moderate bugs
- **L (Large):** 3-5 days - Complex features, major refactoring
- **XL (Extra Large):** 1+ weeks - Major modules, architectural changes

---

## 🎯 Success Metrics (Production Trading Targets)

### Performance Targets
- **Sharpe Ratio:** > 2.0 (industry standard: 1.5-2.0)
- **Max Drawdown:** < 15% (industry standard: 15-20%)
- **Expectancy after costs:** > 0 (win rate is diagnostic)
- **Win Rate:** diagnostic only
- **Profit Factor:** > 2.0 (industry standard: 1.5-2.0)
- **Annual Return:** > 30% (industry standard: 15-25%)

### Operational Targets
- **Uptime:** > 99.9%
- **Order Latency:** < 100ms
- **Slippage:** < 0.1%
- **Deployment Time:** < 5 minutes (blue-green)
- **Failover Time:** < 30 seconds

#!/usr/bin/env python3
"""
QuantShift Unified Trading Bot V3

Universal bot runner that works with any asset class (equity, crypto, forex, etc.)
Uses config-driven executor selection and broker-agnostic strategies.

Architecture:
- Strategies: Asset-agnostic (work on any OHLCV data)
- Executors: Broker-specific (Alpaca, Coinbase, etc.)
- Orchestrator: Manages strategies, regime detection, risk management
- Config: Determines which executor and symbols to use

Usage:
    python run_bot_v3.py --config config/equity_config.yaml
    python run_bot_v3.py --config config/crypto_config.yaml
"""

import os
import sys
import time
import signal
import argparse
import uuid
import yaml
import json
import pandas as pd
from datetime import datetime
from typing import Dict, Any, Optional, List

# Systemd watchdog support
try:
    from systemd import daemon
    SYSTEMD_AVAILABLE = True
except ImportError:
    SYSTEMD_AVAILABLE = False

# Add packages to path
sys.path.insert(0, '/opt/quantshift/packages/core/src')

import structlog

from quantshift_core.strategies.bollinger_bounce import BollingerBounce
from quantshift_core.strategies.rsi_mean_reversion import RSIMeanReversion
from quantshift_core.strategies.breakout_momentum import BreakoutMomentum
from quantshift_core.strategies.keltner_channel import KeltnerChannelStrategy
from quantshift_core.strategies.vwap_reversion import VWAPReversionStrategy
from quantshift_core.strategies.ma_crossover import MACrossoverStrategy
from quantshift_core.strategies.donchian_breakout import DonchianBreakoutStrategy
from quantshift_core.strategies.trade_confident import TradeConfidentSetup, VolatilityBreakoutSetup
from quantshift_core.strategies.band_snap import BandSnapSetup
from quantshift_core.strategies.sprint_break import SprintBreakSetup
from quantshift_core.strategy_orchestrator import StrategyOrchestrator
from quantshift_core.executors import AlpacaExecutor, CoinbaseExecutor
from quantshift_core.state_manager import StateManager
from quantshift_core.metrics import BotMetrics
from quantshift_core.strategy_performance_tracker import StrategyPerformanceTracker
from quantshift_core.trade_record import is_closing_fill
from quantshift_core.trailing_stop_manager import TrailingStopManager

import psycopg2

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()


def require_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    return url


class QuantShiftUnifiedBot:
    """
    Unified trading bot that works with any asset class.
    
    Config-driven design allows running the same bot code with different:
    - Brokers (Alpaca, Coinbase, Interactive Brokers, etc.)
    - Asset classes (equity, crypto, forex, commodities)
    - Strategies (any combination of available strategies)
    - Symbols (any tradeable instruments)
    """
    
    def __init__(self, config_path: str):
        """
        Initialize unified bot from config file.
        
        Args:
            config_path: Path to YAML config file
        """
        self.config = self._load_config(config_path)
        self.running = False
        self.state_manager = None
        self.executor = None
        self.db_conn = None
        self._performance_stop_at = 0.0
        self.performance_tracker = None
        self.trailing_stop_manager = None
        self.bot_name = self.config.get('bot_name', 'quantshift-bot')
        self.recovered_positions = {}
        
        logger.info(
            "bot_initializing",
            bot_type=self.config.get('bot_type', 'unknown'),
            version="3.0"
        )
        
        # Initialize Prometheus metrics
        metrics_port = self.config.get('metrics_port', 9100)
        self.metrics = BotMetrics(
            component_name=self.bot_name.replace('-', '_'),
            port=metrics_port
        )
        self.metrics.set_info(version="3.0", environment="production")
        self.metrics.start_server()
        
        # Initialize components
        self._init_state_manager()
        self._init_strategies()
        self._init_executor()
        self._init_trailing_stop_manager()
        
        # Recover positions from Redis (for failover/restart)
        self._recover_positions()
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        logger.info("bot_initialized", config=config_path)
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info("config_loaded", path=config_path)
            return config
        except Exception as e:
            logger.error("config_load_failed", path=config_path, error=str(e))
            raise
    
    def _init_state_manager(self):
        """Initialize Redis state manager."""
        try:
            self.state_manager = StateManager(
                bot_name=self.config.get('bot_name', 'quantshift-bot')
            )
            logger.info("state_manager_initialized")
        except Exception as e:
            logger.error("state_manager_init_failed", error=str(e))
            raise
    
    def _init_strategies(self):
        """Initialize trading strategies from config."""
        strategy_configs = self.config.get('strategies', [])
        
        if not strategy_configs:
            raise ValueError("No strategies configured")
        
        self.strategies = []
        
        # Strategy registry for dynamic loading
        STRATEGY_MAP = {
            'BollingerBounce': BollingerBounce,
            'RSIMeanReversion': RSIMeanReversion,
            'BreakoutMomentum': BreakoutMomentum,
            'KeltnerChannelStrategy': KeltnerChannelStrategy,
            'VWAPReversionStrategy': VWAPReversionStrategy,
            'MACrossoverStrategy': MACrossoverStrategy,
            'DonchianBreakoutStrategy': DonchianBreakoutStrategy,
            'TradeConfidentSetup': TradeConfidentSetup,
            'VolatilityBreakoutSetup': VolatilityBreakoutSetup,
            'BandSnapSetup': BandSnapSetup,
            'SprintBreakSetup': SprintBreakSetup,
        }
        
        portfolio_max_positions = self.config.get('risk_management', {}).get('max_positions', 10)
        learned = self._load_learned_params()

        for strat_config in strategy_configs:
            strategy_type = strat_config.get('type')
            strategy_params = dict(strat_config.get('params', {}))
            for key, value in (learned.get(strategy_type) or {}).items():
                if key not in ("risk_per_trade", "max_positions"):
                    strategy_params[key] = value
            strategy_params.setdefault('max_positions', portfolio_max_positions)
            
            if strategy_type in STRATEGY_MAP:
                strategy = STRATEGY_MAP[strategy_type](config=strategy_params)
                self.strategies.append(strategy)
                logger.info("strategy_loaded", type=strategy_type, name=strategy.name)
            else:
                logger.warning("unknown_strategy_type", type=strategy_type, available=list(STRATEGY_MAP.keys()))
                continue
        
        logger.info(
            "strategies_loaded",
            count=len(self.strategies),
            strategy_names=[s.name for s in self.strategies]
        )
        
        # Create orchestrator
        orchestrator_config = self.config.get('orchestrator', {})
        capital_allocation = orchestrator_config.get('capital_allocation')
        
        logger.info(
            "capital_allocation_config",
            allocation=capital_allocation,
            has_allocation=capital_allocation is not None
        )
        use_regime_detection = orchestrator_config.get(
            'use_regime_detection',
            self.config.get('market_regime', {}).get('enabled', True),
        )
        use_ml_regime = orchestrator_config.get(
            'use_ml_regime',
            self.config.get('market_regime', {}).get('use_ml_classifier', False),
        )
        use_risk_management = orchestrator_config.get('use_risk_management', True)
        use_sentiment_analysis = orchestrator_config.get('use_sentiment_analysis', False)
        
        self.strategy = StrategyOrchestrator(
            strategies=self.strategies,
            capital_allocation=capital_allocation,
            use_regime_detection=use_regime_detection,
            use_ml_regime=use_ml_regime,
            use_risk_management=use_risk_management,
            use_sentiment_analysis=use_sentiment_analysis,
            redis_client=self.state_manager.redis_client,
            bot_name=self.bot_name,
            db_manager=self.state_manager.db
        )
        
        risk_limits = self.config.get("risk_management") or {}
        if self.strategy.risk_manager is not None and risk_limits.get("max_position_correlation") is not None:
            self.strategy.risk_manager.max_position_correlation = float(risk_limits["max_position_correlation"])

        risk_limits_for_shadow = self.config.get("risk_management") or {}
        style = "equity" if "equity" in (self.bot_name or "") else "crypto"
        self.strategy.shadow_limits = {
            "enabled": orchestrator_config.get("shadow_book", True),
            "style": style,
            "max_positions": int(risk_limits_for_shadow.get("max_positions", 10)),
            "max_weight": float(risk_limits_for_shadow.get("max_position_size", 0.05)),
            "max_new_entries": 2,
            "min_hold_bars": 1 if style == "equity" else 4,
            "shorts": any(strategy.shorts_enabled() for strategy in self.strategies),
            "starting_equity": self.config.get("executor", {}).get("simulated_capital"),
        }

        if orchestrator_config.get("use_strategy_contest"):
            from quantshift_core.strategy_catalog import shadow_strategies
            long_only = not any(strategy.shorts_enabled() for strategy in self.strategies)
            self.strategy.contest_strategies = shadow_strategies(long_only=long_only)
            logger.info(
                "strategy_contest_enabled",
                book=[strategy.name for strategy in self.strategies],
                candidates=[strategy.name for strategy in self.strategy.contest_strategies],
            )
        
        logger.info(
            "orchestrator_initialized",
            num_strategies=len(self.strategies),
            regime_detection=use_regime_detection,
            ml_regime=use_ml_regime,
            risk_management=use_risk_management,
            sentiment_analysis=use_sentiment_analysis
        )
        saved_weights = self._load_learned_state().get("weights")
        if isinstance(saved_weights, dict) and saved_weights:
            self.strategy.learned_weights = saved_weights
            loaded = {strategy.name for strategy in self.strategies}
            kept = {name: float(weight) for name, weight in saved_weights.items() if name in loaded}
            total = sum(kept.values())
            if total > 0:
                self.strategy.capital_allocation = {name: weight / total for name, weight in kept.items()}
    
    def _init_executor(self):
        """Initialize broker-specific executor."""
        executor_config = self.config.get('executor', {})
        executor_type = executor_config.get('type')
        
        if executor_type == 'alpaca':
            self._init_alpaca_executor(executor_config)
        elif executor_type == 'coinbase':
            self._init_coinbase_executor(executor_config)
        elif executor_type == 'kraken':
            self._init_kraken_executor(executor_config)
        else:
            raise ValueError(f"Unknown executor type: {executor_type}")
    
    def _init_alpaca_executor(self, config: Dict[str, Any]):
        """Initialize Alpaca executor for equity trading."""
        from alpaca.trading.client import TradingClient
        from alpaca.data.historical import StockHistoricalDataClient
        
        # Get API credentials from environment
        api_key = os.getenv('APCA_API_KEY_ID')
        secret_key = os.getenv('APCA_API_SECRET_KEY')
        paper = config.get('paper', True)
        
        if not api_key or not secret_key:
            raise ValueError("Alpaca API credentials not found in environment")
        
        # Initialize clients
        alpaca_client = TradingClient(api_key, secret_key, paper=paper)
        data_client = StockHistoricalDataClient(api_key, secret_key)
        
        # Get symbols and risk config
        use_dynamic_symbols = config.get('use_dynamic_symbols', False)
        symbol_universe_config = config.get('symbol_universe')
        symbols = config.get('symbols', ['SPY']) if not use_dynamic_symbols else None
        simulated_capital = config.get('simulated_capital')
        risk_config = self.config.get('risk_management', {})
        
        self.executor = AlpacaExecutor(
            strategy=self.strategy,
            alpaca_client=alpaca_client,
            data_client=data_client,
            symbols=symbols,
            simulated_capital=simulated_capital,
            risk_config=risk_config,
            use_dynamic_symbols=use_dynamic_symbols,
            symbol_universe_config=symbol_universe_config,
            bot_name=self.bot_name,
        )
        
        logger.info(
            "alpaca_executor_initialized",
            paper=paper,
            use_dynamic_symbols=use_dynamic_symbols,
            symbol_count=len(self.executor.symbols) if self.executor.symbols else "lazy_loading",
            simulated_capital=simulated_capital
        )
    
    def _init_coinbase_executor(self, config: Dict[str, Any]):
        """Initialize Coinbase executor for crypto trading."""
        from coinbase.rest import RESTClient
        
        # Get API credentials from environment (support both old and new CDP SDK)
        api_key = os.getenv('COINBASE_API_KEY')
        api_secret = os.getenv('COINBASE_API_SECRET')
        cdp_key_name = os.getenv('CDP_API_KEY_NAME')
        cdp_private_key = os.getenv('CDP_API_KEY_PRIVATE_KEY')
        cdp_private_key_path = os.getenv('CDP_API_KEY_PRIVATE_KEY_PATH')
        
        # If private key path is provided, read the key from file
        if cdp_key_name and cdp_private_key_path:
            try:
                with open(cdp_private_key_path, 'r') as f:
                    cdp_private_key = f.read()
                logger.info("using_cdp_sdk_credentials_from_file", path=cdp_private_key_path)
            except Exception as e:
                logger.error("failed_to_read_private_key_file", path=cdp_private_key_path, error=str(e))
                raise
        
        # Use CDP credentials if available, otherwise fall back to legacy
        if cdp_key_name and cdp_private_key:
            logger.info("using_cdp_sdk_credentials")
            coinbase_client = RESTClient(api_key=cdp_key_name, api_secret=cdp_private_key)
        elif api_key and api_secret:
            logger.info("using_legacy_coinbase_credentials")
            coinbase_client = RESTClient(api_key=api_key, api_secret=api_secret)
        else:
            raise ValueError("Coinbase API credentials not found in environment (need either COINBASE_API_KEY/SECRET or CDP_API_KEY_NAME/PRIVATE_KEY)")
        
        # Initialize client (already done above)
        
        # Get symbols and risk config
        use_dynamic_symbols = config.get('use_dynamic_symbols', False)
        symbol_universe_config = config.get('symbol_universe')
        symbols = config.get('symbols', ['BTC-USD']) if not use_dynamic_symbols else None
        simulated_capital = config.get('simulated_capital', 10000)
        risk_config = self.config.get('risk_management', {})
        
        self.executor = CoinbaseExecutor(
            strategy=self.strategy,
            coinbase_client=coinbase_client,
            symbols=symbols,
            simulated_capital=simulated_capital,
            risk_config=risk_config,
            use_dynamic_symbols=use_dynamic_symbols,
            symbol_universe_config=symbol_universe_config,
            bot_name=self.bot_name,
        )
        
        logger.info(
            "coinbase_executor_initialized",
            use_dynamic_symbols=use_dynamic_symbols,
            symbol_count=len(self.executor.symbols) if self.executor.symbols else "lazy_loading",
            simulated_capital=simulated_capital
        )
    
    def _init_kraken_executor(self, config: Dict[str, Any]):
        """Initialize Kraken executor for crypto margin trading."""
        # Check if simulation mode is enabled
        simulation_mode = config.get('simulation_mode', True)
        
        # Get API credentials from environment
        api_key = os.getenv('KRAKEN_API_KEY', 'SIMULATION')
        api_secret = os.getenv('KRAKEN_API_SECRET', 'SIMULATION')
        
        # In simulation mode, API keys are optional (only used for market data)
        if not simulation_mode and (not api_key or api_key == 'SIMULATION'):
            raise ValueError("Kraken API credentials required for live trading. Set KRAKEN_API_KEY and KRAKEN_API_SECRET")
        
        # Get symbols and risk config
        use_dynamic_symbols = config.get('use_dynamic_symbols', False)
        symbol_universe_config = config.get('symbol_universe')
        symbols = config.get('symbols', ['XXBTZUSD', 'XETHZUSD']) if not use_dynamic_symbols else None
        simulated_capital = config.get('simulated_capital', 5000.0)
        risk_config = self.config.get('risk_management', {})
        max_leverage = config.get('max_leverage', 2.0)
        
        # Choose executor based on simulation mode
        if simulation_mode:
            from quantshift_core.executors.simulated_kraken_executor import SimulatedKrakenExecutor
            self.executor = SimulatedKrakenExecutor(
                strategy=self.strategy,
                kraken_api_key=api_key,
                kraken_api_secret=api_secret,
                symbols=symbols,
                simulated_capital=simulated_capital,
                risk_config=risk_config,
                use_dynamic_symbols=use_dynamic_symbols,
                symbol_universe_config=symbol_universe_config,
                max_leverage=max_leverage,
                bot_name=self.bot_name,
            )
            logger.info(
                "simulated_kraken_executor_initialized",
                mode="SIMULATION",
                use_dynamic_symbols=use_dynamic_symbols,
                symbol_count=len(self.executor.symbols) if self.executor.symbols else "lazy_loading",
                simulated_capital=simulated_capital,
                max_leverage=max_leverage
            )
        else:
            from quantshift_core.executors.kraken_executor import KrakenExecutor
            self.executor = KrakenExecutor(
                strategy=self.strategy,
                kraken_api_key=api_key,
                kraken_api_secret=api_secret,
                symbols=symbols,
                simulated_capital=simulated_capital,
                risk_config=risk_config,
                use_dynamic_symbols=use_dynamic_symbols,
                symbol_universe_config=symbol_universe_config,
                max_leverage=max_leverage,
                bot_name=self.bot_name,
            )
            logger.info(
                "kraken_executor_initialized",
                mode="LIVE",
                use_dynamic_symbols=use_dynamic_symbols,
                symbol_count=len(self.executor.symbols) if self.executor.symbols else "lazy_loading",
                simulated_capital=simulated_capital,
                max_leverage=max_leverage
            )
    
    def _init_trailing_stop_manager(self):
        """Initialize trailing stop manager for position monitoring."""
        try:
            # Get trailing stop configuration
            risk_config = self.config.get('risk_management', {})
            trailing_stop_config = risk_config.get('trailing_stops', {})
            
            # Check if trailing stops are enabled
            if not trailing_stop_config.get('enabled', False):
                logger.info("trailing_stop_manager_disabled", reason="config_disabled")
                return
            
            # Verify executor supports stop orders (both Alpaca and Coinbase do)
            if not hasattr(self.executor, 'place_stop_order') or not hasattr(self.executor, 'cancel_order'):
                logger.warning("trailing_stop_manager_skipped", reason="executor_missing_stop_order_methods")
                return
            
            # Initialize database writer for persistence (will be set later when db_conn is available)
            db_writer = None  # Will be set in run() after database connection
            
            # Initialize trailing stop manager
            self.trailing_stop_manager = TrailingStopManager(
                executor=self.executor,
                db_writer=db_writer,
                config=trailing_stop_config
            )
            
            executor_type = "Alpaca" if isinstance(self.executor, AlpacaExecutor) else "Coinbase"
            logger.info(
                "trailing_stop_manager_initialized",
                executor=executor_type,
                enabled=trailing_stop_config.get('enabled'),
                activation_threshold=f"{trailing_stop_config.get('activation_threshold_pct', 0.01) * 100:.1f}%",
                trail_distance=f"{trailing_stop_config.get('trail_distance_atr_mult', 1.5)}×ATR"
            )
            
        except Exception as e:
            logger.error("trailing_stop_manager_init_failed", error=str(e))
            # Don't raise - trailing stops are optional enhancement
            self.trailing_stop_manager = None
    
    def _recover_positions(self):
        """
        Recover positions from Redis on startup.
        
        This enables:
        1. Bot restart without losing position tracking
        2. Standby failover with full position context
        3. Reconciliation with broker API to handle discrepancies
        4. Risk validation to prevent over-leverage
        """
        try:
            # Load positions from Redis
            redis_positions = self.state_manager.load_positions()
            
            if not redis_positions:
                logger.info("position_recovery_none", message="No positions to recover")
                return
            
            logger.info("position_recovery_started", count=len(redis_positions))
            
            # Get current positions from broker
            try:
                broker_positions = self.executor.get_positions()
                broker_symbols = {pos.symbol for pos in broker_positions}
            except Exception as e:
                logger.warning("broker_positions_fetch_failed", error=str(e))
                broker_symbols = set()
            
            # Get account equity for risk validation
            try:
                account_info = self.executor.get_account()
                account_equity = float(account_info.equity) if hasattr(account_info, 'equity') else float(account_info.get('equity', 0))
            except Exception as e:
                logger.warning("account_equity_fetch_failed", error=str(e))
                account_equity = 0
            
            # Reconcile positions and validate risk
            recovered_count = 0
            discrepancy_count = 0
            total_position_value = 0.0
            
            for symbol, redis_data in redis_positions.items():
                if symbol in broker_symbols:
                    # Position exists in both Redis and broker - recovered successfully
                    self.recovered_positions[symbol] = redis_data
                    recovered_count += 1
                    
                    # Calculate position value
                    quantity = float(redis_data.get('quantity', 0))
                    current_price = float(redis_data.get('current_price', redis_data.get('entry_price', 0)))
                    position_value = abs(quantity * current_price)
                    total_position_value += position_value
                    
                    logger.info(
                        "position_recovered",
                        symbol=symbol,
                        quantity=redis_data.get('quantity'),
                        entry_price=redis_data.get('entry_price'),
                        position_value=position_value
                    )
                else:
                    # Position in Redis but not in broker - likely closed
                    discrepancy_count += 1
                    logger.warning(
                        "position_discrepancy",
                        symbol=symbol,
                        status="closed_at_broker",
                        action="clearing_redis"
                    )
                    # Clear stale position from Redis
                    self.state_manager.clear_position(symbol)
            
            # Validate recovered positions against risk limits
            if account_equity > 0:
                leverage_ratio = total_position_value / account_equity
                max_leverage = 1.0  # Cash account should not exceed 1.0x
                
                if leverage_ratio > max_leverage:
                    logger.warning(
                        "position_recovery_over_leveraged",
                        total_position_value=total_position_value,
                        account_equity=account_equity,
                        leverage_ratio=round(leverage_ratio, 2),
                        max_leverage=max_leverage,
                        action="positions_recovered_but_trading_restricted"
                    )
                    # Note: Positions are recovered but orchestrator should not open new positions
                    # until leverage is reduced through natural position closes
                else:
                    logger.info(
                        "position_recovery_risk_validated",
                        total_position_value=total_position_value,
                        account_equity=account_equity,
                        leverage_ratio=round(leverage_ratio, 2)
                    )
            
            logger.info(
                "position_recovery_complete",
                recovered=recovered_count,
                discrepancies=discrepancy_count,
                total=len(redis_positions),
                total_position_value=round(total_position_value, 2)
            )
            
        except Exception as e:
            logger.error("position_recovery_failed", error=str(e), exc_info=True)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        logger.info("shutdown_signal_received", signal=signum)
        self.running = False
        
        # Save positions to Redis before shutdown
        self._save_positions_on_shutdown()
    
    def _save_positions_on_shutdown(self):
        """Save all open positions to Redis before shutdown for recovery."""
        try:
            positions = self.executor.get_positions()
            
            if not positions:
                logger.info("shutdown_no_positions_to_save")
                return
            
            logger.info("shutdown_saving_positions", count=len(positions))
            
            for pos in positions:
                position_data = {
                    'quantity': pos.quantity,
                    'entry_price': pos.entry_price,
                    'current_price': pos.current_price,
                    'unrealized_pl': pos.unrealized_pl,
                    'saved_at': datetime.utcnow().isoformat()
                }
                
                # Save to Redis
                self.state_manager.save_position(pos.symbol, position_data)
                
                logger.info(
                    "shutdown_position_saved",
                    symbol=pos.symbol,
                    quantity=pos.quantity,
                    entry_price=pos.entry_price
                )
            
            logger.info("shutdown_positions_saved", count=len(positions))
            
        except Exception as e:
            logger.error("shutdown_position_save_failed", error=str(e), exc_info=True)
    
    def _check_emergency_stop(self) -> bool:
        """Check if emergency stop flag is set in Redis.
        
        Returns:
            True if emergency stop is active, False otherwise
        """
        try:
            emergency_key = f"bot:{self.bot_name}:emergency_stop"
            emergency_flag = self.state_manager.redis_client.get(emergency_key)
            
            # Redis client has decode_responses=True, so emergency_flag is already a string
            if emergency_flag and str(emergency_flag).lower() in ['true', '1', 'yes']:
                return True
            return False
            
        except Exception as e:
            logger.error("emergency_stop_check_failed", error=str(e), exc_info=True)
            # Default to False on error - don't trigger emergency stop due to Redis issues
            return False
    
    def _execute_emergency_stop(self, reason: str = "Emergency stop flag triggered"):
        """Execute emergency stop: close all positions and halt trading.
        
        Args:
            reason: Reason for emergency stop (for logging)
        """
        logger.critical(
            "emergency_stop_triggered",
            reason=reason,
            bot_name=self.bot_name
        )
        
        # Record emergency stop in Prometheus
        self.metrics.record_emergency_stop()
        
        try:
            # Get all open positions from broker
            positions = self.executor.get_positions()
            
            if not positions:
                logger.info("emergency_stop_no_positions_to_close")
            else:
                logger.info(
                    "emergency_stop_closing_positions",
                    count=len(positions),
                    symbols=[pos.symbol for pos in positions]
                )
                
                # Backup positions to Redis before closing (for audit trail)
                backup_key = f"bot:{self.bot_name}:emergency_stop_backup:{datetime.utcnow().isoformat()}"
                backup_data = {
                    'reason': reason,
                    'timestamp': datetime.utcnow().isoformat(),
                    'positions': [
                        {
                            'symbol': pos.symbol,
                            'quantity': float(pos.quantity),
                            'entry_price': float(pos.entry_price) if hasattr(pos, 'entry_price') else None,
                            'current_price': float(pos.current_price),
                            'unrealized_pl': float(pos.unrealized_pl)
                        }
                        for pos in positions
                    ]
                }
                try:
                    self.state_manager.redis_client.setex(
                        backup_key,
                        86400 * 7,  # Keep backup for 7 days
                        json.dumps(backup_data)
                    )
                    logger.info("emergency_stop_positions_backed_up", backup_key=backup_key)
                except Exception as e:
                    logger.error("emergency_stop_backup_failed", error=str(e))
                
                # Cancel all pending orders first
                try:
                    from alpaca.trading.requests import CancelOrdersRequest
                    cancel_request = CancelOrdersRequest()
                    self.executor.alpaca_client.cancel_orders(cancel_request)
                    logger.info("emergency_stop_all_orders_cancelled")
                except Exception as e:
                    logger.error("emergency_stop_cancel_orders_failed", error=str(e))
                
                # Check if market is open
                is_market_open = self.executor.is_market_open()
                if not is_market_open:
                    logger.critical(
                        "emergency_stop_market_closed",
                        message="Market is closed - positions cannot be closed until market opens",
                        positions_count=len(positions),
                        symbols=[pos.symbol for pos in positions]
                    )
                
                # Close each position at market price
                closed_symbols = []
                failed_symbols = []
                
                for pos in positions:
                    try:
                        logger.info(
                            "emergency_stop_closing_position",
                            symbol=pos.symbol,
                            quantity=pos.quantity,
                            unrealized_pl=pos.unrealized_pl,
                            market_open=is_market_open
                        )
                        
                        # Close position at market price
                        result = self.executor.close_position(
                            symbol=pos.symbol,
                            quantity=abs(float(pos.quantity)),
                            reason=f"EMERGENCY_STOP: {reason}"
                        )
                        
                        if result:
                            closed_symbols.append(pos.symbol)
                            logger.info(
                                "emergency_stop_position_closed",
                                symbol=pos.symbol,
                                order_id=result.get('id')
                            )
                        else:
                            failed_symbols.append(pos.symbol)
                            logger.error(
                                "emergency_stop_position_close_failed",
                                symbol=pos.symbol,
                                error="close_position returned None - likely market closed"
                            )
                        
                    except Exception as e:
                        failed_symbols.append(pos.symbol)
                        logger.error(
                            "emergency_stop_position_close_failed",
                            symbol=pos.symbol,
                            error=str(e),
                            exc_info=True
                        )
                        # Continue trying to close other positions
                        continue
                
                # Wait briefly for orders to execute
                time.sleep(2)
                
                # Verify positions are closed at broker
                try:
                    remaining_positions = self.executor.get_positions()
                    if remaining_positions:
                        logger.critical(
                            "emergency_stop_positions_still_open",
                            count=len(remaining_positions),
                            symbols=[pos.symbol for pos in remaining_positions]
                        )
                    else:
                        logger.info("emergency_stop_all_positions_verified_closed")
                except Exception as e:
                    logger.error("emergency_stop_verification_failed", error=str(e))
                
                # Clear Redis position cache
                try:
                    pattern = f"bot:{self.bot_name}:position:*"
                    for key in self.state_manager.redis_client.scan_iter(match=pattern):
                        self.state_manager.redis_client.delete(key)
                    logger.info("emergency_stop_position_cache_cleared")
                except Exception as e:
                    logger.error("emergency_stop_cache_clear_failed", error=str(e))
                
                # Clear database positions
                try:
                    # Ensure database connection exists
                    if not self.db_conn:
                        db_url = require_database_url()
                        self.db_conn = psycopg2.connect(db_url)
                        logger.info("emergency_stop_db_connection_established")
                    
                    cursor = self.db_conn.cursor()
                    cursor.execute("""
                        DELETE FROM positions
                        WHERE bot_name = %s
                    """, (self.bot_name,))
                    deleted_count = cursor.rowcount
                    self.db_conn.commit()
                    logger.info("emergency_stop_db_positions_cleared", count=deleted_count)
                except Exception as e:
                    logger.error("emergency_stop_db_clear_failed", error=str(e), exc_info=True)
                
                logger.critical(
                    "emergency_stop_positions_closed",
                    attempted=len(positions),
                    closed=len(closed_symbols),
                    failed=len(failed_symbols),
                    closed_symbols=closed_symbols,
                    failed_symbols=failed_symbols
                )
            
            # Update database status
            if self.db_conn:
                try:
                    cursor = self.db_conn.cursor()
                    cursor.execute("""
                        UPDATE bot_status
                        SET status = 'EMERGENCY_STOPPED',
                            positions_count = 0,
                            updated_at = NOW()
                        WHERE bot_name = %s
                    """, (self.bot_name,))
                    self.db_conn.commit()
                except Exception as e:
                    logger.error("emergency_stop_db_update_failed", error=str(e))
            
            # Stop the bot
            self.running = False
            
            logger.critical(
                "emergency_stop_complete",
                bot_name=self.bot_name,
                reason=reason
            )
            
        except Exception as e:
            logger.critical(
                "emergency_stop_execution_failed",
                error=str(e),
                exc_info=True
            )
            # Still stop the bot even if position closure failed
            self.running = False
    
    def update_state(self):
        """Update bot state in Redis and database."""
        try:
            # Get account and positions from executor
            account = self.executor.get_account()
            positions = self.executor.get_positions()
            
            # Save positions to Redis for recovery
            for pos in positions:
                position_data = {
                    'quantity': pos.quantity,
                    'entry_price': pos.entry_price,
                    'current_price': pos.current_price,
                    'unrealized_pl': pos.unrealized_pl,
                    'updated_at': datetime.utcnow().isoformat()
                }
                self.state_manager.save_position(pos.symbol, position_data)
            
            # Update state manager
            state = {
                'equity': account.equity,
                'cash': account.cash,
                'buying_power': account.buying_power,
                'positions_count': len(positions),
                'positions': [
                    {
                        'symbol': pos.symbol,
                        'quantity': pos.quantity,
                        'entry_price': pos.entry_price,
                        'current_price': pos.current_price,
                        'unrealized_pl': pos.unrealized_pl
                    }
                    for pos in positions
                ],
                'timestamp': datetime.utcnow().isoformat()
            }
            
            self.state_manager.update_state(state)
            
        except Exception as e:
            logger.error("state_update_failed", error=str(e), exc_info=True)
    
    def send_heartbeat(self):
        """Send heartbeat to Redis and PostgreSQL."""
        # Record Prometheus heartbeat
        self.metrics.record_heartbeat()
        
        # Notify systemd watchdog
        if SYSTEMD_AVAILABLE:
            daemon.notify('WATCHDOG=1')
            self.metrics.record_watchdog_notification()
        
        # Send to Redis (don't let failure block DB heartbeat)
        try:
            self.state_manager.heartbeat()
        except Exception as e:
            logger.error("redis_heartbeat_failed", error=str(e))
        
        # Always write to PostgreSQL so dashboard shows correct status
        try:
            self._update_db_heartbeat()
        except Exception as e:
            logger.error("db_heartbeat_failed", error=str(e))
    
    def _update_db_heartbeat(self):
        """Update bot status in PostgreSQL database."""
        try:
            logger.debug("db_heartbeat_starting", bot_name=self.bot_name)
            if not self.db_conn:
                # Get database URL from environment
                db_url = require_database_url()
                self.db_conn = psycopg2.connect(db_url)
                logger.debug("db_connection_established")
                
                # Initialize performance tracker with database connection
                if not self.performance_tracker:
                    starting_capital = getattr(self.executor, "simulated_capital", None)
                    if not starting_capital:
                        try:
                            starting_capital = float(self.executor.get_account().equity)
                        except Exception:
                            starting_capital = 0
                    self.performance_tracker = StrategyPerformanceTracker(
                        self.db_conn,
                        starting_capital=starting_capital or 0,
                    )
                    logger.info("performance_tracker_initialized", starting_capital=starting_capital)
            
            # Get current account info
            account = self.executor.get_account()
            positions = self.executor.get_positions()
            logger.debug("account_info_retrieved", equity=account.equity)
            
            # Calculate total unrealized P&L from positions
            total_unrealized_pl = sum(float(pos.unrealized_pl) for pos in positions)
            
            # Log P&L calculation for debugging
            logger.info(
                "pnl_calculation",
                bot_name=self.bot_name,
                positions_count=len(positions),
                total_unrealized_pl=total_unrealized_pl,
                account_equity=float(account.equity),
                account_unrealized_pl=float(account.unrealized_pl) if hasattr(account, 'unrealized_pl') else None
            )
            
            # Update Prometheus metrics
            self.metrics.set_portfolio_value(float(account.equity), self.bot_name)
            self.metrics.set_positions_open(len(positions), self.bot_name)
            self.metrics.set_daily_pnl(total_unrealized_pl, self.bot_name)
            
            # Determine bot status based on primary/standby role
            is_primary = self.state_manager.is_primary()
            bot_status = 'PRIMARY' if is_primary else 'STANDBY'
            logger.debug("db_heartbeat_status_check", is_primary=is_primary, bot_status=bot_status, bot_name=self.bot_name)
            
            # Upsert bot_status table (INSERT or UPDATE).
            # trades_count follows the trades table so the dashboard matches the Trades page.
            cursor = self.db_conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM trades WHERE bot_name = %s", (self.bot_name,))
            trades_count = int(cursor.fetchone()[0] or 0)
            cursor.execute("""
                INSERT INTO bot_status (
                    id, bot_name, status, last_heartbeat, account_equity, account_cash,
                    buying_power, portfolio_value, unrealized_pl, realized_pl,
                    positions_count, trades_count, created_at, updated_at
                )
                VALUES (%s, %s, %s, NOW(), %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                ON CONFLICT (bot_name) DO UPDATE SET
                    status = EXCLUDED.status,
                    last_heartbeat = EXCLUDED.last_heartbeat,
                    account_equity = EXCLUDED.account_equity,
                    account_cash = EXCLUDED.account_cash,
                    buying_power = EXCLUDED.buying_power,
                    portfolio_value = EXCLUDED.portfolio_value,
                    unrealized_pl = EXCLUDED.unrealized_pl,
                    realized_pl = EXCLUDED.realized_pl,
                    positions_count = EXCLUDED.positions_count,
                    trades_count = EXCLUDED.trades_count,
                    updated_at = NOW()
            """, (
                self.bot_name,  # id (same as bot_name)
                self.bot_name,  # bot_name
                bot_status,
                float(account.equity),
                float(account.cash),
                float(account.buying_power),
                float(account.portfolio_value),
                total_unrealized_pl,
                float(account.realized_pl) if hasattr(account, 'realized_pl') else 0.0,
                len(positions),
                trades_count,
            ))
            rows_updated = cursor.rowcount
            self.db_conn.commit()
            logger.debug("db_heartbeat_updated", bot_name=self.bot_name, status_set=bot_status, rows_updated=rows_updated)
            
            # Sync positions to database for web dashboard
            self._sync_positions_to_db(positions)
            if hasattr(self.executor, "save_paper_cash"):
                self.executor.save_paper_cash(self.bot_name)
            
        except Exception as e:
            logger.error("db_heartbeat_failed", error=str(e), exc_info=True)
            # Reconnect on next attempt
            if self.db_conn:
                try:
                    self.db_conn.close()
                except:
                    pass
                self.db_conn = None
    
    def _load_contest_closes(self) -> List[Dict[str, Any]]:
        """Closed trades the ranker can score. Empty when the table cannot be read."""
        if not self.db_conn:
            return []
        try:
            cursor = self.db_conn.cursor()
            cursor.execute(
                """
                SELECT strategy, pnl, entry_reason
                FROM trades
                WHERE bot_name = %s AND status = 'CLOSED' AND pnl IS NOT NULL
                ORDER BY exited_at DESC
                LIMIT 200
                """,
                (self.bot_name,),
            )
            rows = cursor.fetchall()
            return [
                {"strategy": row[0], "pnl": float(row[1]), "entry_reason": row[2]}
                for row in rows
                if row[1] is not None
            ]
        except Exception as exc:
            logger.warning("contest_closes_unavailable", error=str(exc))
            try:
                self.db_conn.rollback()
            except Exception:
                pass
            return []

    def _record_realized_closes(self, orders: List[Any]) -> None:
        """Count a close from its fill for every book. A flat blink is not a loss."""
        if not orders or not self.performance_tracker:
            return
        for order in orders:
            if not is_closing_fill(order) or order.get("realized_pnl") is None:
                continue
            pnl = float(order["realized_pnl"])
            if abs(pnl) < 0.01:
                logger.info("scratch_close_ignored", symbol=order.get("symbol"), pnl=pnl)
                continue
            self.performance_tracker.update_strategy_performance(
                bot_name=self.bot_name,
                strategy_name=order.get("strategy") or "Unknown",
                trade_pnl=pnl,
                trade_pnl_pct=float(order.get("pnl_pct") or 0),
                is_win=pnl > 0,
            )

    def _close_open_trade(self, cursor, order: Dict[str, Any]) -> None:
        """Mark the latest open row for this symbol closed. A second call is a no-op."""
        fill = float(order.get("fill_price") or 0)
        pnl = order.get("realized_pnl")
        pnl_value = None if pnl is None else float(pnl)
        reason = order.get("exit_reason") or order.get("signal_reason") or order.get("reason") or "position closed"
        cursor.execute(
            """
            UPDATE trades SET
                exit_price = %s,
                status = 'CLOSED',
                exit_reason = %s,
                exited_at = NOW(),
                pnl = COALESCE(%s, CASE
                    WHEN upper(side) = 'SELL' THEN (entry_price - %s) * quantity
                    ELSE (%s - entry_price) * quantity
                END),
                pnl_percent = CASE
                    WHEN entry_price > 0 AND quantity <> 0 AND %s IS NOT NULL
                        THEN %s / (entry_price * quantity) * 100
                    WHEN entry_price > 0 AND upper(side) = 'SELL'
                        THEN (entry_price - %s) / entry_price * 100
                    WHEN entry_price > 0
                        THEN (%s - entry_price) / entry_price * 100
                    ELSE NULL
                END,
                updated_at = NOW()
            WHERE id = (
                SELECT id FROM trades
                WHERE bot_name = %s AND symbol = %s AND status = 'OPEN'
                ORDER BY entered_at DESC
                LIMIT 1
            )
            """,
            (
                fill,
                reason,
                pnl_value,
                fill,
                fill,
                pnl_value,
                pnl_value,
                fill,
                fill,
                self.bot_name,
                order.get("symbol"),
            ),
        )

    def _record_trade_decisions(self, orders: List[Any]) -> None:
        """Store why each filled order happened. Does not place or change orders."""
        if not orders or not self.db_conn:
            return
        self._recorded_close_symbols = set()
        try:
            cursor = self.db_conn.cursor()
            for order in orders:
                if not isinstance(order, dict) or not order.get('symbol'):
                    continue
                if is_closing_fill(order):
                    self._close_open_trade(cursor, order)
                    self._recorded_close_symbols.add(order.get("symbol"))
                    continue
                cursor.execute("""
                    INSERT INTO trades (
                        id, bot_name, symbol, side, quantity, entry_price,
                        status, strategy, signal_type, entry_reason,
                        entered_at, created_at, updated_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, 'OPEN', %s, %s, %s, NOW(), NOW(), NOW())
                """, (
                    str(uuid.uuid4()),
                    self.bot_name,
                    order.get('symbol'),
                    str(order.get('side') or '').upper(),
                    float(order.get('qty') or 0),
                    float(order.get('fill_price') or 0),
                    order.get('strategy') or 'unknown',
                    str(order.get('side') or '').lower(),
                    order.get('entry_reason') or order.get('signal_reason'),
                ))
            self.db_conn.commit()
            logger.info("trade_decisions_recorded", count=len(orders))
        except Exception as e:
            logger.error("trade_decision_record_failed", error=str(e), exc_info=True)
            try:
                self.db_conn.rollback()
            except Exception:
                pass

    def _store_vix_on_latest_regime(self) -> None:
        """Read the VIX level for the dashboard. Equity data only, after the cycle."""
        if 'equity' not in (self.bot_name or '') or not self.db_conn:
            return
        if not hasattr(self.executor, 'get_market_data'):
            return
        try:
            frame = self.executor.get_market_data('VIX', days=5)
            close_col = 'close' if 'close' in frame.columns else ('Close' if 'Close' in frame.columns else None)
            if close_col is None or frame.empty:
                return
            vix = float(frame[close_col].iloc[-1])
            cursor = self.db_conn.cursor()
            cursor.execute("""
                UPDATE regime_history
                SET vix = %s
                WHERE id = (
                    SELECT id FROM regime_history
                    WHERE bot_name = %s
                    ORDER BY timestamp DESC
                    LIMIT 1
                )
            """, (vix, self.bot_name))
            self.db_conn.commit()
        except Exception as e:
            logger.debug("vix_lookup_failed", error=str(e))
            try:
                self.db_conn.rollback()
            except Exception:
                pass

    def _position_pnl_pct(self, pos: Any) -> float:
        """Percent P&L. A short profits when price falls, so its sign follows the side."""
        entry = float(pos.entry_price or 0)
        if entry <= 0:
            return 0.0
        current = float(pos.current_price)
        if float(pos.quantity) < 0 or getattr(pos, "side", None) == "short":
            return (entry - current) / entry * 100
        return (current - entry) / entry * 100

    def _sync_positions_to_db(self, positions: List[Any]) -> None:
        """Sync current positions to database for web dashboard."""
        try:
            if not self.db_conn:
                return
            
            cursor = self.db_conn.cursor()
            
            # Get currently held symbols
            current_symbols = [pos.symbol for pos in positions] if positions else []
            
            # A missing crypto or Kraken symbol is not a closed trade. Those
            # books record the fill. Equity stops fill at the broker between
            # cycles, so a symbol that left the broker book is a real exit.
            already = getattr(self, "_recorded_close_symbols", set())
            if self.performance_tracker and "equity" in (self.bot_name or ""):
                cursor.execute("""
                    SELECT symbol, unrealized_pl, entry_price, current_price, strategy
                    FROM positions 
                    WHERE bot_name = %s AND (symbol != ALL(%s) OR %s = 0)
                """, (self.bot_name, current_symbols if current_symbols else [''], len(current_symbols)))
                
                closed_positions = cursor.fetchall()
                
                # Update strategy performance for each closed position
                for symbol, unrealized_pl, entry_price, current_price, strategy_name in closed_positions:
                    if symbol in already:
                        continue
                    self._close_open_trade(cursor, {
                        "symbol": symbol,
                        "fill_price": float(current_price or 0),
                        "realized_pnl": None if unrealized_pl is None else float(unrealized_pl),
                        "reason": "broker position closed",
                    })
                    if unrealized_pl is not None and entry_price and current_price:
                        # Calculate P&L percentage
                        pnl_pct = ((current_price - entry_price) / entry_price * 100) if entry_price > 0 else 0
                        is_win = unrealized_pl > 0
                        
                        # Update strategy performance
                        self.performance_tracker.update_strategy_performance(
                            bot_name=self.bot_name,
                            strategy_name=strategy_name or 'StrategyOrchestrator',
                            trade_pnl=float(unrealized_pl),
                            trade_pnl_pct=pnl_pct,
                            is_win=is_win
                        )
                        
                        logger.info(
                            "strategy_performance_updated",
                            symbol=symbol,
                            strategy=strategy_name,
                            pnl=unrealized_pl,
                            pnl_pct=pnl_pct,
                            is_win=is_win
                        )
            
            # Delete positions no longer held
            if current_symbols:
                cursor.execute("""
                    DELETE FROM positions 
                    WHERE bot_name = %s AND symbol != ALL(%s)
                """, (self.bot_name, current_symbols))
            else:
                # No positions held, delete all
                cursor.execute("""
                    DELETE FROM positions 
                    WHERE bot_name = %s
                """, (self.bot_name,))
            
            # Upsert each position
            for pos in positions:
                # Generate deterministic ID from bot_name and symbol
                position_id = f"{self.bot_name}_{pos.symbol}"
                
                stop_loss = None
                take_profit = None
                meta = getattr(pos, "metadata", None) or {}
                strategy_name = meta.get("strategy") or None
                if not strategy_name:
                    strategy_name = "Unknown"
                    try:
                        redis_key = f"bot:{self.bot_name}:position:{pos.symbol}"
                        position_data = self.state_manager.redis_client.get(redis_key)
                        if position_data:
                            import json
                            pos_dict = json.loads(position_data)
                            strategy_name = pos_dict.get("strategy") or "Unknown"
                    except Exception as e:
                        logger.debug("strategy_attribution_lookup_failed", symbol=pos.symbol, error=str(e))
               
                if meta.get("stop_loss") is not None:
                    stop_loss = float(meta["stop_loss"])
                if meta.get("take_profit") is not None:
                    take_profit = float(meta["take_profit"])
                side = str(getattr(pos, "side", None) or "long").lower()
                if side not in ("long", "short"):
                    side = "long"
                cursor.execute("""
                    INSERT INTO positions (
                        id, bot_name, symbol, quantity, entry_price, current_price,
                        market_value, cost_basis, unrealized_pl, unrealized_pl_pct,
                        strategy, stop_loss, take_profit, side, entered_at, created_at, updated_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW(), NOW())
                    ON CONFLICT (bot_name, symbol) DO UPDATE SET
                        quantity = EXCLUDED.quantity,
                        current_price = EXCLUDED.current_price,
                        market_value = EXCLUDED.market_value,
                        unrealized_pl = EXCLUDED.unrealized_pl,
                        unrealized_pl_pct = EXCLUDED.unrealized_pl_pct,
                        stop_loss = COALESCE(EXCLUDED.stop_loss, positions.stop_loss),
                        take_profit = COALESCE(EXCLUDED.take_profit, positions.take_profit),
                        side = EXCLUDED.side,
                        strategy = CASE
                            WHEN EXCLUDED.strategy <> 'Unknown' THEN EXCLUDED.strategy
                            ELSE positions.strategy
                        END,
                        updated_at = NOW()
                """, (
                    position_id,
                    self.bot_name,
                    pos.symbol,
                    float(pos.quantity),
                    float(pos.entry_price),
                    float(pos.current_price),
                    float(pos.market_value),
                    float(pos.cost_basis) if hasattr(pos, 'cost_basis') else float(pos.market_value),
                    float(pos.unrealized_pl),
                    self._position_pnl_pct(pos),
                    strategy_name,
                    stop_loss,
                    take_profit,
                    side,
                ))
            
            self.db_conn.commit()
            logger.debug("positions_synced_to_db", count=len(positions))
            
        except Exception as e:
            logger.error("position_sync_failed", error=str(e), exc_info=True)
            if self.db_conn:
                try:
                    self.db_conn.rollback()
                except:
                    pass
    
    def _register_open_stops(self):
        """Hand open positions that already have a stop to the trailer."""
        if not self.trailing_stop_manager:
            return
        try:
            positions = self.executor.get_positions()
        except Exception as e:
            logger.warning("trailing_register_skipped", error=str(e))
            return
        for pos in positions:
            meta = getattr(pos, "metadata", None) or {}
            stop = meta.get("stop_loss")
            if not stop or pos.symbol in self.trailing_stop_manager.position_trackers:
                continue
            self.trailing_stop_manager.add_position(
                symbol=pos.symbol,
                bot_name=self.bot_name,
                entry_price=float(pos.entry_price),
                quantity=float(pos.quantity),
                stop_loss=float(stop),
                side=str(getattr(pos, "side", None) or "long"),
            )

    def _update_trailing_stops(self):
        """Update trailing stops for all open positions."""
        try:
            self._register_open_stops()
            # Get current positions
            positions = self.executor.get_positions()
            
            if not positions:
                return
            
            # Build current prices dict
            current_prices = {}
            atr_values = {}
            
            for pos in positions:
                symbol = pos.symbol
                current_prices[symbol] = float(pos.current_price)
                
                # Calculate ATR for the symbol
                try:
                    # Fetch recent bars for ATR calculation
                    df = self.executor.get_market_data(symbol, days=30)
                    if df is not None and len(df) >= 14:
                        # Calculate ATR (Average True Range)
                        high = df['high']
                        low = df['low']
                        close = df['close']
                        
                        tr1 = high - low
                        tr2 = abs(high - close.shift())
                        tr3 = abs(low - close.shift())
                        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
                        atr = tr.rolling(window=14).mean().iloc[-1]
                        
                        atr_values[symbol] = float(atr)
                    else:
                        # Fallback: estimate ATR as 2% of price
                        atr_values[symbol] = current_prices[symbol] * 0.02
                        logger.debug("atr_estimated_fallback", symbol=symbol, atr=atr_values[symbol])
                        
                except Exception as e:
                    # Fallback: estimate ATR as 2% of price
                    atr_values[symbol] = current_prices[symbol] * 0.02
                    logger.warning("atr_calculation_failed", symbol=symbol, error=str(e))
            
            # Update trailing stops
            self.trailing_stop_manager.update_positions(current_prices, atr_values)
            
            # Get stats for logging
            stats = self.trailing_stop_manager.get_stats()
            if stats['active_trailing_stops'] > 0:
                logger.info(
                    "trailing_stops_updated",
                    total_positions=stats['total_positions'],
                    active_trailing=stats['active_trailing_stops'],
                    locked_profit=f"${stats['total_locked_profit']:.2f}"
                )
            
        except Exception as e:
            logger.error("trailing_stop_update_error", error=str(e), exc_info=True)
            raise
    
    def _learned_state_path(self):
        from pathlib import Path
        return Path("/opt/quantshift/data/learned") / f"{self.bot_name}.json"

    def _load_learned_state(self) -> Dict[str, Any]:
        path = self._learned_state_path()
        if not path.exists():
            return {}
        try:
            return json.loads(path.read_text())
        except Exception as exc:
            logger.warning("learned_state_unreadable", error=str(exc))
            return {}

    def _load_learned_params(self) -> Dict[str, Any]:
        params = self._load_learned_state().get("params") or {}
        return params if isinstance(params, dict) else {}

    def _save_learned_state(self, state: Dict[str, Any]) -> None:
        path = self._learned_state_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state, indent=2, default=str))

    def _maybe_learn(self) -> None:
        """Score every strategy once a day. Equity waits until the market is closed.

        The history is daily bars, so another pass the same day would study the
        same candles. The pass covers every strategy. Parameter search stays on
        one strategy per pass because that search is the slow part.
        """
        if not getattr(self, "_book_ready", False):
            return
        if time.time() - getattr(self, "_started_at", time.time()) < 120:
            return
        if "equity" in (self.bot_name or "") and self.executor.is_market_open():
            return
        state = self._load_learned_state()
        if time.time() - float(state.get("last_run_epoch") or 0) < 20 * 3600:
            return
        if SYSTEMD_AVAILABLE:
            daemon.notify("WATCHDOG=1")
        self._run_lesson(state)

    def _run_lesson(self, state: Dict[str, Any]) -> None:
        from quantshift_core.strategy_learner import blend_allocation, exam_settings, learn_settings, symbol_pool

        positions = []
        try:
            positions = self.executor.get_positions() or []
        except Exception as exc:
            logger.warning("lesson_positions_unreadable", error=str(exc))
        held = [getattr(pos, "symbol", None) for pos in positions]
        universe = list(getattr(self.executor, "symbols", None) or [])
        pool = symbol_pool(held, universe)
        strategies = list(self.strategies or [])
        if not pool or not strategies:
            return

        strategy_cursor = int(state.get("strategy_cursor") or 0) % len(strategies)
        symbol_cursor = int(state.get("symbol_cursor") or 0) % len(pool)
        symbol = pool[symbol_cursor]
        tune = strategies[strategy_cursor]
        state["strategy_cursor"] = strategy_cursor + 1
        state["symbol_cursor"] = symbol_cursor + 1
        state["last_run_epoch"] = time.time()
        state["last_symbol"] = symbol
        self._save_learned_state(state)

        try:
            frame = self.executor.get_market_data(symbol, days=400)
        except Exception as exc:
            logger.warning("lesson_history_failed", symbol=symbol, error=str(exc))
            return
        if frame is not None and not getattr(frame, "symbol", None):
            try:
                frame.symbol = symbol
            except Exception:
                pass

        capital = float(getattr(self.executor, "simulated_capital", None) or 100000)
        scores: Dict[str, Any] = {}
        for strategy in strategies:
            if SYSTEMD_AVAILABLE:
                daemon.notify("WATCHDOG=1")
            metrics = exam_settings(type(strategy), dict(strategy.config or {}), frame, capital)
            if metrics:
                scores[strategy.name] = metrics.get("sharpe")
        logger.info("strategy_exam", symbol=symbol, scores=scores)

        if SYSTEMD_AVAILABLE:
            daemon.notify("WATCHDOG=1")
        lesson = learn_settings(type(tune), dict(tune.config or {}), frame, capital)
        if lesson:
            updated = type(tune)(config=lesson["params"])
            self.strategies[strategy_cursor] = updated
            saved = state.setdefault("params", {})
            saved[tune.name] = lesson["params"]
            if lesson.get("test_metrics"):
                scores[tune.name] = lesson["test_metrics"].get("sharpe")
            logger.info(
                "strategy_lesson_adopted",
                strategy=tune.name,
                symbol=symbol,
                tuned=lesson["tuned"],
                test_sharpe=lesson["test_metrics"].get("sharpe"),
            )
        else:
            logger.info("strategy_lesson_kept", strategy=tune.name, symbol=symbol)

        current = dict(getattr(self.strategy, "capital_allocation", None) or {})
        if not current:
            share = 1.0 / len(strategies)
            current = {strategy.name: share for strategy in strategies}
        weights = blend_allocation(current, scores)
        state["weights"] = weights
        state["last_scores"] = scores
        self.strategy.learned_weights = weights
        self.strategy.capital_allocation = weights
        self._save_learned_state(state)
        logger.info("strategy_weights_updated", symbol=symbol, weights=weights)

    def _refresh_closed_market_regime(self) -> None:
        """Record equity's regime from the last daily bars while the market is closed.

        The strategy cycle does not run after the close, so the regime reading
        would otherwise freeze at the last open-market pass.
        """
        if not getattr(self, "_book_ready", False):
            return
        if not hasattr(self.executor, "get_market_data"):
            return
        if SYSTEMD_AVAILABLE:
            daemon.notify("WATCHDOG=1")
        frame = self.executor.get_market_data("SPY", days=200)
        if frame is None or len(getattr(frame, "index", [])) < 30:
            logger.warning("closed_market_regime_skipped", reason="not enough SPY history")
            return
        account = self.executor.get_account()
        positions = self.executor.get_positions() or []
        # Signals are discarded. This pass only stores the regime reading.
        self.strategy.generate_signals({"_regime_SPY": frame}, account, positions)
        logger.info("closed_market_regime_refreshed")

    def _decide_closed_equity_shadow(self) -> None:
        """Let the AI equity book judge the last finished daily bar after the close.

        House orders stay off. The weekend refresh used to pass only a regime
        frame, so the model never saw Friday's finished bar.
        """
        if not getattr(self, "_book_ready", False):
            return
        if not hasattr(self.executor, "get_market_data"):
            return
        if hasattr(self.executor, "_ensure_symbols_loaded"):
            self.executor._ensure_symbols_loaded()
        spy = self.executor.get_market_data("SPY", days=200)
        last_bar = str(spy.index[-1]) if spy is not None and len(getattr(spy, "index", [])) else None
        if last_bar and getattr(self.strategy, "_shadow_bar", None) == last_bar:
            from quantshift_core.ai_house_book import touch_ai_heartbeat
            touch_ai_heartbeat(self.bot_name)
            return
        symbols = list(getattr(self.executor, "symbols", None) or ["SPY"])
        market = {}
        for symbol in symbols:
            try:
                frame = self.executor.get_market_data(symbol, days=200)
            except Exception:
                continue
            if frame is not None and len(getattr(frame, "index", [])):
                market[symbol] = frame
        if not market:
            logger.warning("closed_market_shadow_skipped", reason="no finished daily bars")
            return
        account = self.executor.get_account()
        from quantshift_core.shadow_book import start_shadow
        start_shadow(self.strategy, market, account)
        logger.info("closed_market_shadow_checked", symbols=len(market))

    def _apply_performance_stops(self):
        """Stop a setup whose closed book is losing money.

        Win rate is ignored. A low hit rate stays on when expectancy is positive.
        A high hit rate turns off when the average trade loses money.
        """
        settings = self.config.get("adaptive_optimization") or {}
        if not settings.get("enable_auto_disable", False):
            return
        if self.strategy is None or time.time() - self._performance_stop_at < 900:
            return
        self._performance_stop_at = time.time()
        minimum = int(settings.get("min_trades_for_optimization", 30))
        try:
            if not self.db_conn or getattr(self.db_conn, "closed", 1):
                self.db_conn = psycopg2.connect(require_database_url())
            cursor = self.db_conn.cursor()
            cursor.execute(
                """
                SELECT strategy_name, total_trades, win_rate, profit_factor,
                       avg_win, avg_loss, losing_trades
                FROM strategy_performance
                WHERE bot_name = %s
                """,
                (self.bot_name,),
            )
            rows = cursor.fetchall()
            self.db_conn.commit()
        except Exception as exc:
            logger.error("performance_stop_failed", error=str(exc))
            if self.db_conn:
                self.db_conn.rollback()
            return
        loaded = {strategy.name for strategy in self.strategy.strategies}
        from quantshift_core.honest_evaluation import should_stand_down
        for name, trades, win_rate, profit_factor, avg_win, avg_loss, losing in rows:
            if name not in loaded or int(trades or 0) < minimum:
                continue
            rate = float(win_rate or 0)
            if rate > 1:
                rate = rate / 100.0
            wins = rate
            losses = 1.0 - rate
            expectancy = None
            if avg_win is not None or avg_loss is not None:
                expectancy = (wins * float(avg_win or 0)) - (losses * float(avg_loss or 0))
            score = {
                "trades": int(trades or 0),
                "expectancy": expectancy if expectancy is not None else (
                    -1.0 if profit_factor is not None and float(profit_factor) < 1 else 1.0
                ),
                "profit_factor": None if profit_factor is None else float(profit_factor),
            }
            if not should_stand_down(score, min_closes=minimum):
                continue
            if name in self.strategy.disabled_strategies:
                continue
            self.strategy.disabled_strategies.add(name)
            logger.info(
                "strategy_disabled_for_performance",
                strategy=name,
                expectancy=score["expectancy"],
                profit_factor=score["profit_factor"],
                trades=int(trades),
                losing_trades=int(losing or 0),
            )

    def run(self):
        """Main bot loop with hot-standby failover support."""
        self.running = True
        self._started_at = time.time()
        
        cycle_interval = self.config.get('cycle_interval_seconds', 60)
        heartbeat_interval = self.config.get('heartbeat_interval_seconds', 30)
        
        last_cycle_time = 0
        last_heartbeat_time = 0
        last_primary_check = 0
        last_learn_check = 0
        is_primary = False
        self._book_ready = False
        
        logger.info(
            "bot_started",
            cycle_interval=cycle_interval,
            heartbeat_interval=heartbeat_interval
        )
        
        # Notify systemd that we're ready
        if SYSTEMD_AVAILABLE:
            daemon.notify('READY=1')
            logger.info("systemd_ready_notification_sent")
        
        while self.running:
            try:
                current_time = time.time()
                
                # Check for emergency stop flag (highest priority)
                if self._check_emergency_stop():
                    logger.critical("emergency_stop_flag_detected")
                    self._execute_emergency_stop("Emergency stop flag set in Redis")
                    break
                
                # Check if this instance should be primary
                # Only check every 5 seconds to avoid rapid switching
                if current_time - last_primary_check >= 5:
                    try:
                        was_primary = is_primary
                        is_primary = self.state_manager.is_primary()
                        last_primary_check = current_time
                        
                        if is_primary and not was_primary:
                            logger.info("became_primary", bot_name=self.bot_name)
                            # Load state from Redis when becoming primary
                            state = self.state_manager.load_state()
                            if state:
                                logger.info("state_loaded_from_redis", keys=list(state.keys()))
                            
                            # Recover positions from broker on startup
                            try:
                                recovery_stats = self.executor.recover_positions_on_startup(
                                    db_session=self.db_conn,
                                    bot_name=self.bot_name
                                )
                                self.recovered_positions = recovery_stats
                                logger.info(
                                    "position_recovery_complete",
                                    broker_positions=recovery_stats.get('broker_positions', 0),
                                    db_positions=recovery_stats.get('db_positions', 0),
                                    orphaned_added=recovery_stats.get('orphaned_added', 0),
                                    ghosts_removed=recovery_stats.get('ghosts_removed', 0)
                                )
                            except Exception as e:
                                logger.error("position_recovery_failed", error=str(e))
                                self._book_ready = False
                            else:
                                self._book_ready = True
                                self._register_open_stops()
                        elif not is_primary and was_primary:
                            logger.info("became_standby", bot_name=self.bot_name)
                            self._book_ready = False
                    except Exception as e:
                        logger.error("primary_check_failed", error=str(e))
                        is_primary = False
                        self._book_ready = False
                
                # Send heartbeat (only if primary)
                if is_primary and current_time - last_heartbeat_time >= heartbeat_interval:
                    self.send_heartbeat()
                    last_heartbeat_time = current_time
                
                # Run strategy cycle only after the open book has been read.
                # A cycle that runs against an empty read will buy another batch.
                if is_primary and self._book_ready and current_time - last_cycle_time >= cycle_interval:
                    # Check emergency stop again before starting cycle (immediate response)
                    if self._check_emergency_stop():
                        logger.critical("emergency_stop_flag_detected_before_cycle")
                        self._execute_emergency_stop("Emergency stop flag set in Redis")
                        break
                    
                    # Check if market is open (for equity) or always run (for crypto)
                    if self.executor.is_market_open():
                        self._apply_performance_stops()
                        logger.info("strategy_cycle_starting")
                        
                        # Time the cycle for metrics
                        cycle_start = time.time()
                        
                        try:
                            if getattr(self.strategy, "contest_strategies", None):
                                self.strategy.closed_trades = self._load_contest_closes()
                            # Run strategy cycle via executor
                            cycle_result = self.executor.run_strategy_cycle()
                            executed_orders = (
                                cycle_result.get('orders_executed', [])
                                if isinstance(cycle_result, dict)
                                else cycle_result
                            )
                            self._record_trade_decisions(executed_orders or [])
                            self._record_realized_closes(executed_orders or [])
                            self._store_vix_on_latest_regime()
                            
                            # Update state after cycle
                            self.update_state()
                            
                            # Record cycle duration
                            cycle_duration = time.time() - cycle_start
                            self.metrics.record_cycle_duration(cycle_duration)
                            
                            # Record symbols loaded
                            if hasattr(self.executor, 'symbols') and self.executor.symbols:
                                self.metrics.set_symbols_loaded(len(self.executor.symbols))
                            
                            logger.info(
                                "strategy_cycle_completed",
                                orders_executed=len(executed_orders),
                                duration=cycle_duration
                            )
                            
                            # Update trailing stops if manager is initialized
                            if self.trailing_stop_manager:
                                try:
                                    self._update_trailing_stops()
                                except Exception as e:
                                    logger.error("trailing_stop_update_failed", error=str(e), exc_info=True)
                                    # Don't fail the cycle if trailing stops fail
                            
                        except Exception as e:
                            # Record cycle error
                            self.metrics.record_cycle_error(type(e).__name__)
                            raise
                    else:
                        logger.debug("market_closed")
                        if "equity" in (self.bot_name or ""):
                            try:
                                self._refresh_closed_market_regime()
                            except Exception as exc:
                                logger.warning("closed_market_regime_failed", error=str(exc))
                            try:
                                self._decide_closed_equity_shadow()
                            except Exception as exc:
                                logger.warning("closed_market_shadow_failed", error=str(exc))
                    
                    last_cycle_time = current_time

                if is_primary and self._book_ready and current_time - last_learn_check >= 60:
                    last_learn_check = current_time
                    try:
                        self._maybe_learn()
                    except Exception as exc:
                        logger.error("strategy_lesson_failed", error=str(exc), exc_info=True)
                
                # Sleep briefly to avoid busy-waiting (0.1s for fast emergency stop response)
                time.sleep(0.1)
                
            except KeyboardInterrupt:
                logger.info("keyboard_interrupt")
                break
            except Exception as e:
                logger.error("bot_error", error=str(e), exc_info=True)
                self.metrics.record_cycle_error("general_error")
                time.sleep(10)  # Wait before retrying
        
        logger.info("bot_stopped")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='QuantShift Unified Trading Bot V3')
    parser.add_argument(
        '--config',
        type=str,
        required=True,
        help='Path to config file (e.g., config/equity_config.yaml)'
    )
    
    args = parser.parse_args()
    
    # Initialize and run bot
    bot = QuantShiftUnifiedBot(args.config)
    bot.run()


if __name__ == '__main__':
    main()

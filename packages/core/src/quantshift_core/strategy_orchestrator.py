"""
Strategy Orchestrator - Multi-Strategy Execution Manager

Manages multiple trading strategies simultaneously with capital allocation,
conflict resolution, performance tracking, and market regime adaptation.
"""

from types import SimpleNamespace
from typing import List, Dict, Optional, Any
from datetime import datetime
import pandas as pd
import structlog

from .strategies.base_strategy import BaseStrategy, Signal, SignalType, Account, Position
from .market_regime import MarketRegimeDetector, MarketRegime
from .risk_manager import RiskManager, CircuitBreakerStatus
from .ml_regime_classifier import MLRegimeClassifier
from .sentiment_analyzer import SentimentAnalyzer

logger = structlog.get_logger()


def _db_float(value: Any) -> Optional[float]:
    """NumPy scalars must be plain floats or Postgres sees np.float64 as SQL."""
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _scale_size(size: float, factor: float) -> float:
    """Scale a position. Whole share counts stay whole. A fractional coin quantity stays fractional."""
    scaled = float(size) * float(factor)
    if float(size) == int(float(size)) and float(size) >= 1:
        return int(scaled)
    return scaled


class StrategyOrchestrator:
    """
    Orchestrates multiple trading strategies with capital allocation.
    
    Responsibilities:
    - Manage multiple strategies simultaneously
    - Allocate capital per strategy (static or regime-based)
    - Aggregate signals from all strategies
    - Resolve conflicts (multiple strategies signaling same symbol)
    - Track performance per strategy
    - Adapt to market regimes
    - Enforce portfolio-level risk limits
    """
    
    def __init__(
        self,
        strategies: List[BaseStrategy],
        capital_allocation: Optional[Dict[str, float]] = None,
        use_regime_detection: bool = False,
        regime_detector: Optional[MarketRegimeDetector] = None,
        use_ml_regime: bool = False,
        ml_regime_classifier: Optional[MLRegimeClassifier] = None,
        use_risk_management: bool = True,
        risk_manager: Optional[RiskManager] = None,
        use_sentiment_analysis: bool = False,
        sentiment_analyzer: Optional[SentimentAnalyzer] = None,
        metrics: Optional[Any] = None,
        redis_client: Optional[Any] = None,
        bot_name: Optional[str] = None,
        db_manager: Optional[Any] = None
    ):
        """
        Initialize the orchestrator.
        
        Args:
            strategies: List of strategy instances
            capital_allocation: Dict mapping strategy name to allocation % (0-1)
                               If None, equal allocation across all strategies
            use_regime_detection: Enable dynamic allocation based on market regime
            regime_detector: MarketRegimeDetector instance (created if None and use_regime_detection=True)
            use_ml_regime: Use ML-based regime classifier instead of rule-based
            ml_regime_classifier: MLRegimeClassifier instance (created if None and use_ml_regime=True)
            use_risk_management: Enable portfolio-level risk management
            risk_manager: RiskManager instance (created if None and use_risk_management=True)
            use_sentiment_analysis: Enable sentiment-based signal filtering
            sentiment_analyzer: SentimentAnalyzer instance (created if None and use_sentiment_analysis=True)
        """
        self.name = "MultiStrategy"  # For compatibility with AlpacaExecutor
        self.strategies = strategies
        self.use_regime_detection = use_regime_detection
        self.use_ml_regime = use_ml_regime
        self.use_risk_management = use_risk_management
        self.use_sentiment_analysis = use_sentiment_analysis
        self.metrics = metrics
        self.redis_client = redis_client
        self.bot_name = bot_name
        self.db_manager = db_manager
        self.logger = logger.bind(orchestrator="StrategyOrchestrator")
        self.latest_indicators: Dict[str, Any] = {}
        
        # Initialize regime detector if needed
        if use_regime_detection:
            if use_ml_regime:
                # Use ML-based regime classifier
                self.ml_regime_classifier = ml_regime_classifier or MLRegimeClassifier()
                self.regime_detector = None
                self.logger.info("Using ML-based regime classifier")
            else:
                # Use rule-based regime detector
                self.regime_detector = regime_detector or MarketRegimeDetector()
                self.ml_regime_classifier = None
                self.logger.info("Using rule-based regime detector")
            
            self.base_allocation = capital_allocation  # Store base allocation
            self.capital_allocation = capital_allocation or self._equal_allocation()
            self.learned_weights = None
        else:
            self.regime_detector = None
            self.ml_regime_classifier = None
            self.base_allocation = None
            # Set capital allocation
            if capital_allocation is None:
                # Equal allocation
                allocation_pct = 1.0 / len(strategies)
                self.capital_allocation = {
                    strategy.name: allocation_pct for strategy in strategies
                }
            else:
                self.capital_allocation = capital_allocation
            self.learned_weights = None
        
        # Initialize risk manager if needed
        if use_risk_management:
            self.risk_manager = risk_manager or RiskManager()
        else:
            self.risk_manager = None
        
        # Initialize sentiment analyzer if needed
        if use_sentiment_analysis:
            self.sentiment_analyzer = sentiment_analyzer or SentimentAnalyzer(redis_client=redis_client)
            self.logger.info("Using sentiment analysis for signal filtering")
        else:
            self.sentiment_analyzer = None
            
        # Ensure all strategies have capital allocation
        missing_strategies = [s.name for s in strategies if s.name not in self.capital_allocation]
        if missing_strategies:
            self.logger.warning(
                "strategies_missing_allocation",
                missing=missing_strategies,
                using_equal_allocation=True
            )
            # Fallback to equal allocation for missing strategies
            self.capital_allocation = self._equal_allocation()
        
        # Validate allocation sums to 1.0
        total_allocation = sum(self.capital_allocation.values())
        if not (0.99 <= total_allocation <= 1.01):  # Allow small floating point error
            raise ValueError(f"Capital allocation must sum to 1.0, got {total_allocation}")
        
        self.current_regime = MarketRegime.UNKNOWN
        self.regime_risk_multiplier = 1.0
        self.contest_strategies = []
        self.closed_trades = []
        self.contest_min_closes = 30
        self.last_contest = None
        
        # Strategy failure tracking
        self.strategy_failures = {strategy.name: 0 for strategy in strategies}
        self.disabled_strategies = set()
        self.max_consecutive_failures = 3
        
        self.logger.info(
            "orchestrator_initialized",
            num_strategies=len(strategies),
            strategies=[s.name for s in strategies],
            allocation=self.capital_allocation,
            regime_detection=use_regime_detection,
            risk_management=use_risk_management
        )
    
    def _equal_allocation(self) -> Dict[str, float]:
        """Create equal allocation across all strategies."""
        allocation_pct = 1.0 / len(self.strategies)
        return {strategy.name: allocation_pct for strategy in self.strategies}
    
    def _market_breadth(self, market_data: Dict[str, Any]) -> Optional[float]:
        """Share of symbols in this cycle trading above their 20-day average."""
        above = 0
        total = 0
        for frame in market_data.values():
            if frame is None or not hasattr(frame, "columns"):
                continue
            close_col = "close" if "close" in frame.columns else ("Close" if "Close" in frame.columns else None)
            if close_col is None or len(frame) < 20:
                continue
            close = frame[close_col]
            average = close.rolling(20).mean().iloc[-1]
            price = close.iloc[-1]
            if pd.isna(average) or average == 0 or pd.isna(price):
                continue
            total += 1
            if price > average:
                above += 1
        if total == 0:
            return None
        return above / total

    def _stamp_decision(self, signal: Signal) -> None:
        """Copy the current regime and sentiment onto the signal. Does not change size or side."""
        if signal.metadata is None:
            signal.metadata = {}
        info = self.latest_indicators or {}
        regime = self.current_regime
        signal.metadata["regime"] = regime.value if hasattr(regime, "value") else (str(regime) if regime else None)
        signal.metadata["regime_confidence"] = info.get("ml_confidence", info.get("confidence"))
        signal.metadata["trend_slope"] = info.get("trend_slope")
        signal.metadata["volatility"] = info.get("volatility", info.get("vol_ratio"))
        signal.metadata["market_breadth"] = info.get("market_breadth")
        signal.metadata["vix"] = info.get("vix")
        if self.sentiment_analyzer:
            try:
                score, count, _articles = self.sentiment_analyzer.get_sentiment(signal.symbol)
                signal.metadata["sentiment_score"] = score
                signal.metadata["sentiment_articles"] = count
            except Exception as exc:
                self.logger.debug("sentiment_snapshot_failed", symbol=signal.symbol, error=str(exc))

    def _quiet_note(self, symbol: str, data, strategy, positions: List[Position]) -> dict:
        held = any(
            position.symbol == symbol and abs(float(position.quantity or 0)) > 0
            for position in positions or []
        )
        if held:
            return {
                "symbol": symbol,
                "finished_hour": None,
                "squeeze": None,
                "pivot": None,
                "reason": "position already open",
            }
        from .strategies.trade_confident import quiet_hour_gates, quiet_washout
        from .strategies.band_snap import quiet_band
        shorts = bool(strategy.config.get("enable_shorts", False))
        gate = quiet_hour_gates(data, shorts)
        gate.update(quiet_washout(data, shorts))
        gate.update(quiet_band(data, shorts))
        return {"symbol": symbol, **gate}

    def _publish_quiet_hour(self, notes: List[dict]) -> None:
        """Record why the volatility break stayed quiet. The gates are unchanged."""
        def failed(key: str) -> int:
            return sum(1 for note in notes if note.get(key) is False)

        report = {
            "checked": len(notes),
            "unfinished": failed("finished_hour"),
            "no_squeeze": failed("squeeze"),
            "no_pivot": failed("pivot"),
            "already_open": sum(1 for note in notes if note.get("reason") == "position already open"),
            "no_washout": sum(1 for note in notes if note.get("washout") is False),
            "no_band": sum(1 for note in notes if note.get("band") is False),
            "passed": sum(
                1 for note in notes
                if note.get("finished_hour") and note.get("squeeze") and note.get("pivot")
            ),
            "examples": notes[:8],
            "updated": datetime.utcnow().isoformat(),
        }
        self.last_quiet_hour = report
        self.logger.info(
            "quiet_hour",
            checked=report["checked"],
            unfinished=report["unfinished"],
            no_squeeze=report["no_squeeze"],
            no_pivot=report["no_pivot"],
            already_open=report["already_open"],
            no_washout=report["no_washout"],
            no_band=report["no_band"],
            passed=report["passed"],
        )
        client = getattr(self, "redis_client", None)
        if not client or not getattr(self, "bot_name", None):
            return
        try:
            import json
            client.setex(f"quiet-hour:{self.bot_name}", 3600, json.dumps(report))
        except Exception as exc:
            self.logger.warning("quiet_hour_publish_failed", error=str(exc))

    def _publish_contest(self, journal: dict) -> None:
        """Store the latest candidate journal. Does not place an order."""
        orders = journal.get("orders") or []
        self.logger.info(
            "strategy_contest",
            regime=journal.get("regime"),
            symbols=journal.get("symbols"),
            orders=len(orders),
            shadow_winners=len(journal.get("shadow_winners") or []),
            stood_down=len(journal.get("stood_down") or []),
        )
        client = getattr(self, "redis_client", None)
        if not client or not getattr(self, "bot_name", None):
            return
        try:
            import json
            client.setex(f"contest:{self.bot_name}", 3600, json.dumps(journal))
        except Exception as exc:
            self.logger.warning("contest_publish_failed", error=str(exc))

    def generate_signals(
        self,
        market_data: Dict[str, Any],
        account: Account,
        positions: List[Position]
    ) -> List[Signal]:
        """
        Generate signals from all strategies and aggregate them.
        
        Args:
            market_data: Market data for all symbols (dict of symbol -> DataFrame)
            account: Current account information
            positions: Current open positions
            
        Returns:
            List of aggregated signals from all strategies
        """
        all_signals = []
        
        # Update regime detection if enabled
        if self.use_regime_detection:
            # Prefer a long SPY history. _regime_SPY is not a tradable symbol.
            if '_regime_SPY' in market_data:
                regime_symbol = '_regime_SPY'
            elif 'SPY' in market_data:
                regime_symbol = 'SPY'
            else:
                regime_symbol = next(symbol for symbol in market_data if not str(symbol).startswith('_regime_'))
            regime_data = market_data[regime_symbol]
            
            # Detect current regime (ML or rule-based)
            if self.use_ml_regime and self.ml_regime_classifier:
                # ML-based regime detection
                regime_name, confidence = self.ml_regime_classifier.predict_regime(regime_data)
                regime = MarketRegime[regime_name]
                
                # Get allocation and risk multiplier from ML classifier
                allocation_dict = self.ml_regime_classifier.get_regime_allocation(regime_name)
                risk_multiplier = self.ml_regime_classifier.get_risk_multiplier(regime_name)
                
                indicators = {'ml_confidence': confidence, 'regime': regime_name}
            else:
                # Rule-based regime detection
                regime, indicators = self.regime_detector.detect_regime(regime_data)
                allocation_dict = self.regime_detector.get_regime_allocation(regime)
                risk_multiplier = self.regime_detector.get_risk_multiplier(regime)

            if self.use_ml_regime and self.ml_regime_classifier:
                features = self.ml_regime_classifier._extract_features(regime_data)
                if isinstance(features, dict):
                    indicators['trend_slope'] = features.get('sma_50_slope', indicators.get('trend_slope'))
                    indicators['volatility'] = features.get('atr_ratio', indicators.get('volatility'))
            indicators['volatility'] = indicators.get('volatility', indicators.get('vol_ratio'))
            indicators['market_breadth'] = self._market_breadth(market_data)
            indicators['vix'] = indicators.get('vix')
            self.latest_indicators = indicators
            
            # Update allocation if regime changed
            if regime != self.current_regime:
                self.current_regime = regime
                self.regime_risk_multiplier = risk_multiplier
                
                # Merge regime allocation with current allocation
                # Ensure all loaded strategies have allocation
                loaded = {s.name for s in self.strategies}
                allocation_dict = {k: v for k, v in allocation_dict.items() if k in loaded}
                missing_strategies = [s.name for s in self.strategies if s.name not in allocation_dict]
                if missing_strategies:
                    # Give missing strategies equal share of remaining allocation
                    equal_share = 1.0 / len(self.strategies)
                    for strategy_name in missing_strategies:
                        allocation_dict[strategy_name] = equal_share
                
                # Normalize to ensure sum is 1.0
                total = sum(allocation_dict.values())
                if total > 0:
                    self.capital_allocation = {k: v/total for k, v in allocation_dict.items()}
                else:
                    # Fallback to equal allocation if regime dict is empty
                    self.capital_allocation = self._equal_allocation()
                if self.learned_weights:
                    from .strategy_learner import smooth_allocation
                    self.capital_allocation = smooth_allocation(
                        self.capital_allocation,
                        self.learned_weights,
                    )
                    loaded = {s.name for s in self.strategies}
                    self.capital_allocation = {
                        name: weight for name, weight in self.capital_allocation.items() if name in loaded
                    }
                    total = sum(self.capital_allocation.values())
                    if total > 0:
                        self.capital_allocation = {
                            name: weight / total for name, weight in self.capital_allocation.items()
                        }
                
                self.logger.info(
                    "regime_allocation_updated",
                    regime=regime.value if hasattr(regime, 'value') else regime,
                    method='ml' if self.use_ml_regime else 'rule_based',
                    allocation=self.capital_allocation,
                    risk_multiplier=self.regime_risk_multiplier,
                    indicators=indicators
                )
            
            # Store regime data in database (every cycle for dashboard access)
            if hasattr(self, 'db_manager') and self.db_manager:
                try:
                    with self.db_manager.session() as session:
                        from datetime import datetime
                        import json
                        from sqlalchemy import text
                        session.execute(
                            text("""
                            INSERT INTO regime_history 
                            (bot_name, regime, method, confidence, risk_multiplier, allocation, timestamp,
                             trend_slope, volatility, market_breadth, vix)
                            VALUES (:bot_name, :regime, :method, :confidence, :risk_multiplier, CAST(:allocation AS jsonb), :timestamp,
                                    :trend_slope, :volatility, :market_breadth, :vix)
                            """),
                            {
                                'bot_name': self.bot_name,
                                'regime': regime.name if hasattr(regime, 'name') else str(regime).upper(),
                                'method': 'ml' if self.use_ml_regime else 'rule_based',
                                'confidence': _db_float(indicators.get('ml_confidence', indicators.get('confidence', 1.0))),
                                'risk_multiplier': _db_float(self.regime_risk_multiplier),
                                'allocation': json.dumps(self.capital_allocation),
                                'timestamp': datetime.utcnow(),
                                'trend_slope': _db_float(indicators.get('trend_slope')),
                                'volatility': _db_float(indicators.get('volatility', indicators.get('vol_ratio'))),
                                'market_breadth': _db_float(indicators.get('market_breadth')),
                                'vix': _db_float(indicators.get('vix')),
                            }
                        )
                except Exception as e:
                    self.logger.warning("failed_to_store_regime_in_db", error=str(e))
            
            # Store regime data in Redis for dashboard access (every cycle, not just on change)
            # This ensures dashboard always has fresh data even if regime stays the same
            if hasattr(self, 'redis_client') and self.redis_client:
                import json
                from datetime import datetime
                regime_data = {
                    'regime': regime.name if hasattr(regime, 'name') else str(regime).upper(),
                    'method': 'ml' if self.use_ml_regime else 'rule_based',
                    'allocation': self.capital_allocation,
                    'risk_multiplier': self.regime_risk_multiplier,
                    'confidence': indicators.get('ml_confidence', 1.0),
                    'timestamp': datetime.utcnow().isoformat()
                }
                try:
                    self.redis_client.setex(
                        f'bot:{self.bot_name}:regime',
                        3600,  # Expire after 1 hour
                        json.dumps(regime_data)
                    )
                except Exception as e:
                    self.logger.warning("failed_to_store_regime_in_redis", error=str(e))
        
        quiet_notes = []
        # Generate signals from each strategy
        for strategy in self.strategies:
            # Skip disabled strategies
            if strategy.name in self.disabled_strategies:
                self.logger.debug(
                    "strategy_disabled_skipping",
                    strategy=strategy.name,
                    consecutive_failures=self.strategy_failures[strategy.name]
                )
                continue
            
            try:
                # Create virtual account with allocated capital
                allocated_account = self._create_allocated_account(
                    account, 
                    self.capital_allocation[strategy.name]
                )
                
                # Every open position is visible. Filtering on a strategy tag
                # hid the book, so exits never fired and buys repeated.
                strategy_positions = list(positions)
                
                # Generate signals for each symbol. Regime-only frames are not traded.
                for symbol, data in market_data.items():
                    if str(symbol).startswith('_regime_'):
                        continue
                    try:
                        data.symbol = symbol
                    except Exception:
                        pass
                    self.logger.debug(
                        "strategy_generating_signals",
                        strategy=strategy.name,
                        symbol=symbol,
                        data_rows=len(data) if hasattr(data, '__len__') else 'unknown',
                        allocated_capital=allocated_account.equity
                    )
                    
                    signals = strategy.generate_signals(
                        data,
                        allocated_account,
                        strategy_positions
                    )
                    if strategy.__class__.__name__ == "VolatilityBreakoutSetup" and not signals:
                        quiet_notes.append(self._quiet_note(symbol, data, strategy, strategy_positions))
                    
                    self.logger.debug(
                        "strategy_signals_generated",
                        strategy=strategy.name,
                        symbol=symbol,
                        signals_count=len(signals)
                    )
                    
                    # Tag signals with strategy name and apply regime risk adjustment
                    for signal in signals:
                        if signal.metadata is None:
                            signal.metadata = {}
                        signal.metadata['strategy'] = strategy.name
                        signal.metadata['capital_allocation'] = self.capital_allocation[strategy.name]
                        self._stamp_decision(signal)
                        
                        # Apply regime risk multiplier to position size
                        if self.use_regime_detection and signal.position_size:
                            original_size = signal.position_size
                            signal.position_size = _scale_size(signal.position_size, self.regime_risk_multiplier)
                            signal.metadata['regime'] = self.current_regime.value
                            signal.metadata['risk_multiplier'] = self.regime_risk_multiplier
                            signal.metadata['original_position_size'] = original_size
                        
                        # Apply sentiment analysis
                        if self.use_sentiment_analysis and self.sentiment_analyzer:
                            # Check if signal should be filtered
                            should_filter, filter_reason = self.sentiment_analyzer.should_filter_signal(
                                signal.symbol,
                                signal.signal_type.value
                            )
                            
                            if should_filter:
                                signal.metadata['sentiment_filtered'] = True
                                signal.metadata['sentiment_filter_reason'] = filter_reason
                                self.logger.warning(
                                    "signal_filtered_by_sentiment",
                                    symbol=signal.symbol,
                                    signal_type=signal.signal_type.value,
                                    reason=filter_reason
                                )
                                continue  # Skip this signal
                            
                            # Get confidence boost
                            confidence_boost = self.sentiment_analyzer.get_confidence_boost(
                                signal.symbol,
                                signal.signal_type.value
                            )
                            
                            # Apply confidence boost to position size
                            if signal.position_size and confidence_boost != 1.0:
                                original_size = signal.position_size
                                signal.position_size = _scale_size(signal.position_size, confidence_boost)
                                signal.metadata['sentiment_boost'] = confidence_boost
                                signal.metadata['sentiment_adjusted_from'] = original_size
                    
                    all_signals.extend(signals)
                
                # Strategy executed successfully - reset failure counter
                if self.strategy_failures[strategy.name] > 0:
                    self.logger.info(
                        "strategy_recovered",
                        strategy=strategy.name,
                        previous_failures=self.strategy_failures[strategy.name]
                    )
                    self.strategy_failures[strategy.name] = 0
                    
            except Exception as e:
                # Increment failure counter
                self.strategy_failures[strategy.name] += 1
                
                # Record failure in Prometheus metrics
                if self.metrics:
                    self.metrics.record_strategy_failure(strategy.name)
                
                import traceback
                self.logger.error(
                    "strategy_error",
                    strategy=strategy.name,
                    error=str(e),
                    error_type=type(e).__name__,
                    traceback=traceback.format_exc(),
                    consecutive_failures=self.strategy_failures[strategy.name],
                    max_failures=self.max_consecutive_failures
                )
                
                # Disable strategy if max failures reached
                if self.strategy_failures[strategy.name] >= self.max_consecutive_failures:
                    self.disabled_strategies.add(strategy.name)
                    
                    # Update disabled strategies metric
                    if self.metrics:
                        self.metrics.set_strategies_disabled(len(self.disabled_strategies))
                    
                    self.logger.critical(
                        "strategy_disabled",
                        strategy=strategy.name,
                        consecutive_failures=self.strategy_failures[strategy.name],
                        reason="Max consecutive failures reached"
                    )
                
                # Continue with other strategies (don't crash the bot)

        if quiet_notes:
            self._publish_quiet_hour(quiet_notes)

        if self.contest_strategies:
            from .strategy_contest import run_contest
            all_signals, journal = run_contest(
                live_signals=all_signals,
                shadows=self.contest_strategies,
                market_data=market_data,
                account=account,
                positions=positions,
                regime=self.current_regime,
                closes=self.closed_trades or [],
                book_names=[strategy.name for strategy in self.strategies],
                min_closes=self.contest_min_closes,
            )
            self.last_contest = journal
            self._publish_contest(journal)
        
        # Resolve conflicts
        resolved_signals = self._resolve_conflicts(all_signals)
        
        # Validate signals against risk limits
        if self.use_risk_management and self.risk_manager:
            validated_signals = []
            rejected_count = 0
            
            accepted_buys = []
            for signal in resolved_signals:
                is_valid, reason = self.risk_manager.validate_signal(
                    signal,
                    account,
                    positions,
                    market_data
                )
                if (
                    is_valid
                    and signal.signal_type == SignalType.BUY
                    and accepted_buys
                    and market_data
                ):
                    pending_reason = self.risk_manager.correlation_block_reason(
                        accepted_buys,
                        signal.symbol,
                        market_data,
                    )
                    if pending_reason:
                        is_valid = False
                        reason = pending_reason

                if is_valid:
                    validated_signals.append(signal)
                    if signal.signal_type == SignalType.BUY:
                        accepted_buys.append(SimpleNamespace(symbol=signal.symbol))
                else:
                    rejected_count += 1
                    self.logger.warning(
                        "signal_rejected_by_risk_manager",
                        symbol=signal.symbol,
                        signal_type=signal.signal_type.value,
                        reason=reason
                    )
            
            self.logger.info(
                "signals_generated",
                total_signals=len(all_signals),
                resolved_signals=len(resolved_signals),
                validated_signals=len(validated_signals),
                rejected_by_risk=rejected_count
            )
            
            self._start_shadow(market_data, account)
            return validated_signals
        else:
            self.logger.info(
                "signals_generated",
                total_signals=len(all_signals),
                resolved_signals=len(resolved_signals)
            )
            
            self._start_shadow(market_data, account)
            return resolved_signals

    def _start_shadow(self, market_data: Dict[str, Any], account: Account) -> None:
        """Journal the model book after the live signals are already chosen."""
        try:
            from .shadow_book import start_shadow
            start_shadow(self, market_data, account)
        except Exception as exc:
            self.logger.warning("shadow_book_failed", error=str(exc))
    
    def _create_allocated_account(
        self,
        account: Account,
        allocation: float
    ) -> Account:
        """
        Create a virtual account with allocated capital.
        
        Args:
            account: Original account
            allocation: Allocation percentage (0-1)
            
        Returns:
            Account with allocated capital
        """
        allocated_equity = account.equity * allocation
        
        self.logger.debug(
            "allocated_account_created",
            original_equity=account.equity,
            allocation_pct=allocation,
            allocated_equity=allocated_equity
        )
        
        return Account(
            equity=allocated_equity,
            buying_power=account.buying_power * allocation,
            cash=account.cash * allocation,
            portfolio_value=account.portfolio_value * allocation
        )
    
    def _resolve_conflicts(self, signals: List[Signal]) -> List[Signal]:
        """
        Resolve conflicts when multiple strategies signal the same symbol.
        
        Current strategy: Take the signal with highest confidence.
        Future: Could implement more sophisticated conflict resolution.
        
        Args:
            signals: List of all signals
            
        Returns:
            List of resolved signals (one per symbol)
        """
        if not signals:
            return []
        
        # Group signals by symbol and type
        signal_groups: Dict[tuple, List[Signal]] = {}
        for signal in signals:
            key = (signal.symbol, signal.signal_type)
            if key not in signal_groups:
                signal_groups[key] = []
            signal_groups[key].append(signal)
        
        # Resolve conflicts
        resolved = []
        for (symbol, signal_type), group in signal_groups.items():
            if len(group) == 1:
                # No conflict
                resolved.append(group[0])
            else:
                # Multiple strategies signaling same symbol
                # Take signal with highest confidence
                best_signal = max(group, key=lambda s: s.confidence)
                
                self.logger.info(
                    "conflict_resolved",
                    symbol=symbol,
                    signal_type=signal_type.value,
                    num_conflicts=len(group),
                    strategies=[s.metadata.get('strategy') for s in group],
                    selected_strategy=best_signal.metadata.get('strategy')
                )
                
                resolved.append(best_signal)
        
        return resolved
    
    def get_strategy_performance(self) -> Dict[str, Dict[str, Any]]:
        """
        Get performance metrics for each strategy.
        
        Returns:
            Dict mapping strategy name to performance metrics
        """
        performance = {}
        
        for strategy in self.strategies:
            try:
                metrics = strategy.get_performance_metrics()
                performance[strategy.name] = metrics
            except Exception as e:
                self.logger.error(
                    "performance_error",
                    strategy=strategy.name,
                    error=str(e)
                )
                performance[strategy.name] = {"error": str(e)}
        
        return performance

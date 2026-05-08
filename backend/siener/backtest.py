"""
Siener AI — Backtesting Engine.

Tests the analysis pipeline against historical data to measure:
- Directional accuracy (bullish/bearish calls vs actual)
- Price target accuracy
- Confidence calibration
- Risk assessment performance
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

import numpy as np
import pandas as pd

from siener.data import DataCollector
from siener.engine.cycles import CycleDetector
from siener.engine.patterns import PatternCatalog
from siener.engine.scoring import ConfidenceScorer

logger = logging.getLogger(__name__)


@dataclass
class BacktestTrade:
    """A single backtested analysis and its outcome."""
    date: str
    price: float
    direction: str
    confidence: float
    target_7d: float
    target_30d: float
    actual_7d: float
    actual_30d: float
    correct_7d: bool
    correct_30d: bool
    target_error_7d_pct: float
    target_error_30d_pct: float


@dataclass
class BacktestResult:
    """Complete backtest results."""
    symbol: str
    period_start: str
    period_end: str
    total_analyses: int
    directional_accuracy_7d: float
    directional_accuracy_30d: float
    avg_target_error_7d: float
    avg_target_error_30d: float
    confidence_calibration: dict   # confidence bucket -> actual accuracy
    best_confidence_threshold: float
    profit_factor: float
    avg_confidence: float
    trades: list[BacktestTrade]
    summary: str


class Backtester:
    """
    Walk-forward backtesting of Siener analysis.

    At each historical point, runs the full analysis pipeline and
    compares predictions against what actually happened.
    """

    def __init__(self):
        self.data = DataCollector()
        self.cycles = CycleDetector()
        self.patterns = PatternCatalog()
        self.scorer = ConfidenceScorer()

    def backtest(
        self,
        symbol: str,
        period: str = "5y",
        step_days: int = 30,
        min_data_days: int = 252,
        forecast_horizons: list[int] | None = None,
    ) -> BacktestResult:
        """
        Run walk-forward backtest.

        Args:
            symbol: Ticker symbol
            period: How far back to fetch data
            step_days: Days between each analysis point
            min_data_days: Minimum data needed for first analysis
            forecast_horizons: Forward periods to test (default: [7, 30])

        Returns:
            BacktestResult with full accuracy metrics
        """
        if forecast_horizons is None:
            forecast_horizons = [7, 30]

        df = self.data.fetch(symbol, period=period)
        if df.empty:
            return self._empty_result(symbol)

        df.columns = [c.lower() for c in df.columns]

        trades = []
        total_bars = len(df)

        # Walk forward: starting after min_data, step by step_days
        for i in range(min_data_days, total_bars - max(forecast_horizons), step_days):
            try:
                trade = self._analyze_point(
                    df=df,
                    analysis_idx=i,
                    forecast_horizons=forecast_horizons,
                    symbol=symbol,
                )
                if trade:
                    trades.append(trade)
            except Exception as e:
                logger.debug(f"Backtest point {i} failed: {e}")
                continue

        if not trades:
            return self._empty_result(symbol)

        return self._compute_results(symbol, df, trades, forecast_horizons)

    def _analyze_point(
        self,
        df: pd.DataFrame,
        analysis_idx: int,
        forecast_horizons: list[int],
        symbol: str,
    ) -> Optional[BacktestTrade]:
        """Run analysis at a single historical point."""
        # Slice data up to the analysis point
        historical = df.iloc[:analysis_idx + 1].copy()
        if len(historical) < 100:
            return None

        current_price = float(historical['close'].iloc[-1])
        date_str = str(historical.index[-1])[:10]

        # Run analysis on what was known at that point
        cycle = self.cycles.analyze(historical, symbol)
        pattern = self.patterns.analyze(historical, symbol)
        confidence = self.scorer.score(symbol, historical, cycle, pattern)

        # Get actual future prices
        actual = {}
        for h in forecast_horizons:
            future_idx = analysis_idx + h
            if future_idx < len(df):
                actual[h] = float(df['close'].iloc[future_idx])
            else:
                actual[h] = float(df['close'].iloc[-1])

        # Get predicted targets
        targets = confidence.price_targets

        target_7d = targets.get("7_day", {}).get("target", current_price)
        target_30d = targets.get("30_day", {}).get("target", current_price)
        actual_7d = actual.get(7, current_price)
        actual_30d = actual.get(30, current_price)

        # Determine if direction was correct
        predicted_up = confidence.direction == "bullish"
        actual_up_7d = actual_7d > current_price
        actual_up_30d = actual_30d > current_price

        correct_7d = (predicted_up == actual_up_7d) or confidence.direction == "neutral"
        correct_30d = (predicted_up == actual_up_30d) or confidence.direction == "neutral"

        # Target error (how far off was the target vs actual)
        if actual_7d > 0:
            target_error_7d = abs(target_7d - actual_7d) / actual_7d
        else:
            target_error_7d = 1.0

        if actual_30d > 0:
            target_error_30d = abs(target_30d - actual_30d) / actual_30d
        else:
            target_error_30d = 1.0

        return BacktestTrade(
            date=date_str,
            price=current_price,
            direction=confidence.direction,
            confidence=confidence.overall_confidence,
            target_7d=target_7d,
            target_30d=target_30d,
            actual_7d=actual_7d,
            actual_30d=actual_30d,
            correct_7d=correct_7d,
            correct_30d=correct_30d,
            target_error_7d_pct=round(target_error_7d * 100, 2),
            target_error_30d_pct=round(target_error_30d * 100, 2),
        )

    def _compute_results(
        self,
        symbol: str,
        df: pd.DataFrame,
        trades: list[BacktestTrade],
        horizons: list[int],
    ) -> BacktestResult:
        """Compute aggregate backtest metrics."""
        n = len(trades)

        # Directional accuracy
        acc_7d = sum(1 for t in trades if t.correct_7d) / n
        acc_30d = sum(1 for t in trades if t.correct_30d) / n

        # Average target error
        avg_err_7d = np.mean([t.target_error_7d_pct for t in trades])
        avg_err_30d = np.mean([t.target_error_30d_pct for t in trades])

        # Confidence calibration: bucket by 0.1 increments
        buckets = {}
        for t in trades:
            bucket = round(t.confidence * 10) / 10  # 0.0, 0.1, ..., 1.0
            if bucket not in buckets:
                buckets[bucket] = {"correct": 0, "total": 0}
            buckets[bucket]["total"] += 1
            if t.correct_7d:
                buckets[bucket]["correct"] += 1

        calibration = {}
        for bucket in sorted(buckets.keys()):
            b = buckets[bucket]
            calibration[f"{bucket:.1f}"] = {
                "accuracy": round(b["correct"] / b["total"], 3) if b["total"] > 0 else 0,
                "count": b["total"],
            }

        # Best confidence threshold (where accuracy > confidence)
        best_threshold = 0.5
        for bucket, data in calibration.items():
            if data["accuracy"] > float(bucket) and data["count"] >= 3:
                best_threshold = float(bucket)

        # Profit factor: simulate simple strategy (buy when bullish, sell when bearish)
        returns = []
        for t in trades:
            if t.direction == "bullish":
                ret = (t.actual_30d - t.price) / t.price
            elif t.direction == "bearish":
                ret = (t.price - t.actual_30d) / t.price
            else:
                ret = 0
            returns.append(ret)

        positive = sum(r for r in returns if r > 0)
        negative = abs(sum(r for r in returns if r < 0))
        profit_factor = positive / max(negative, 0.0001)

        avg_conf = np.mean([t.confidence for t in trades])

        # Summary
        summary = (
            f"Siener backtest: {symbol} | {n} analyses over {trades[0].date} to {trades[-1].date}\n"
            f"Directional accuracy: {acc_7d:.0%} (7d), {acc_30d:.0%} (30d)\n"
            f"Avg target error: {avg_err_7d:.1f}% (7d), {avg_err_30d:.1f}% (30d)\n"
            f"Profit factor: {profit_factor:.2f} | Best threshold: {best_threshold:.0%} confidence"
        )

        return BacktestResult(
            symbol=symbol,
            period_start=trades[0].date,
            period_end=trades[-1].date,
            total_analyses=n,
            directional_accuracy_7d=round(acc_7d, 4),
            directional_accuracy_30d=round(acc_30d, 4),
            avg_target_error_7d=round(avg_err_7d, 2),
            avg_target_error_30d=round(avg_err_30d, 2),
            confidence_calibration=calibration,
            best_confidence_threshold=round(best_threshold, 2),
            profit_factor=round(profit_factor, 2),
            avg_confidence=round(avg_conf, 4),
            trades=trades,
            summary=summary,
        )

    def _empty_result(self, symbol: str) -> BacktestResult:
        return BacktestResult(
            symbol=symbol,
            period_start="",
            period_end="",
            total_analyses=0,
            directional_accuracy_7d=0.0,
            directional_accuracy_30d=0.0,
            avg_target_error_7d=0.0,
            avg_target_error_30d=0.0,
            confidence_calibration={},
            best_confidence_threshold=0.5,
            profit_factor=0.0,
            avg_confidence=0.0,
            trades=[],
            summary="No data available for backtest.",
        )

"""
Siener AI — Main Analysis Orchestrator.

Ties together all engine components into a single analysis pipeline.
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import numpy as np
import pandas as pd

from siener.data import DataCollector
from siener.engine import CycleDetector, PatternCatalog, CorrelationEngine, ConfidenceScorer
from siener.engine.cycles import CycleAnalysis
from siener.engine.patterns import PatternAnalysis, PatternType
from siener.engine.correlation import CorrelationAnalysis
from siener.engine.scoring import ConfidenceReport

logger = logging.getLogger(__name__)


@dataclass
class FullAnalysis:
    """Complete Siener AI analysis for a symbol."""
    symbol: str
    timestamp: str

    # Price data
    current_price: float
    price_change_1d: float
    price_change_5d: float
    price_change_20d: float

    # Engine results
    cycle_analysis: Optional[dict]
    pattern_analysis: Optional[dict]
    correlation_analysis: Optional[dict]

    # Confidence
    confidence: dict
    price_targets: dict[str, dict]
    risk_level: str

    # AI-generated insights
    key_insights: list[str]


class SienerOrchestrator:
    """
    Main orchestrator — runs full Siener analysis on any symbol.
    """

    def __init__(
        self,
        data_collector: DataCollector | None = None,
        cycle_detector: CycleDetector | None = None,
        pattern_catalog: PatternCatalog | None = None,
        correlation_engine: CorrelationEngine | None = None,
        confidence_scorer: ConfidenceScorer | None = None,
    ):
        self.data = data_collector or DataCollector()
        self.cycles = cycle_detector or CycleDetector()
        self.patterns = pattern_catalog or PatternCatalog()
        self.correlation = correlation_engine or CorrelationEngine()
        self.scorer = confidence_scorer or ConfidenceScorer()

    def analyze(
        self,
        symbol: str,
        period: str = "2y",
        interval: str = "1d",
        include_correlation: bool = True,
    ) -> FullAnalysis:
        """
        Run complete Siener AI analysis on a symbol.

        Args:
            symbol: Ticker symbol (e.g., 'AAPL', 'SPY')
            period: Data period to fetch
            interval: Data interval
            include_correlation: Whether to run correlation analysis

        Returns:
            FullAnalysis with all engine results and confidence scores
        """
        # Step 1: Fetch data
        df = self.data.fetch(symbol, period=period, interval=interval)

        if df.empty:
            return self._empty_analysis(symbol)

        current_price = float(df['close'].iloc[-1])
        price_change_1d = self._pct_change(df, -2, -1)
        price_change_5d = self._pct_change(df, -6, -1)
        price_change_20d = self._pct_change(df, -21, -1)

        # Step 2: Run engine analyses in order
        # 2a: Cycle Detection
        cycle = self.cycles.analyze(df, symbol)

        # 2b: Pattern Matching
        pattern = self.patterns.analyze(df, symbol)

        # 2c: Correlation (lightweight — just the symbol's own data)
        if include_correlation:
            # Get some related symbols
            related = self._get_related_symbols(symbol)
            market_data = self.data.fetch_multi(related, period="1mo")
            market_data[symbol] = df
            correlation = self.correlation.analyze(symbol, market_data)
        else:
            correlation = None

        # Step 3: Confidence Scoring
        confidence = self.scorer.score(
            symbol=symbol,
            df=df,
            cycle_analysis=cycle,
            pattern_analysis=pattern,
            correlation_analysis=correlation,
        )

        # Step 4: Generate insights
        insights = self._generate_insights(cycle, pattern, correlation, confidence)

        return FullAnalysis(
            symbol=symbol.upper(),
            timestamp=datetime.now().isoformat(),
            current_price=current_price,
            price_change_1d=price_change_1d,
            price_change_5d=price_change_5d,
            price_change_20d=price_change_20d,
            cycle_analysis=self._cycle_to_dict(cycle),
            pattern_analysis=self._pattern_to_dict(pattern),
            correlation_analysis=self._correlation_to_dict(correlation) if correlation else None,
            confidence={
                "overall": confidence.overall_confidence,
                "direction": confidence.direction,
                "risk_level": confidence.risk_level,
                "factors": [
                    {
                        "name": f.name,
                        "score": f.score,
                        "weight": f.weight,
                        "confidence": f.confidence,
                        "explanation": f.explanation,
                    }
                    for f in confidence.factors
                ],
                "summary": confidence.summary,
            },
            price_targets=confidence.price_targets,
            risk_level=confidence.risk_level,
            key_insights=insights,
        )

    def analyze_global(self, symbols: list[str] | None = None) -> dict:
        """
        Global market analysis across multiple key symbols.

        Args:
            symbols: List of symbols to analyze (defaults to key indices)

        Returns:
            Dict with global analysis
        """
        if symbols is None:
            symbols = ["SPY", "QQQ", "IWM", "GLD", "TLT", "VIX"]

        results = {}
        for sym in symbols:
            try:
                analysis = self.analyze(sym, period="6mo", include_correlation=False)
                results[sym] = analysis
            except Exception as e:
                logger.warning(f"Failed to analyze {sym}: {e}")

        # Compute global sentiment
        sentiments = [
            r.confidence["direction"]
            for r in results.values()
            if r.confidence.get("direction")
        ]

        bullish = sentiments.count("bullish")
        bearish = sentiments.count("bearish")
        neutral = sentiments.count("neutral")

        if bullish > bearish:
            global_sentiment = "bullish"
        elif bearish > bullish:
            global_sentiment = "bearish"
        else:
            global_sentiment = "neutral"

        return {
            "analysis_date": datetime.now().strftime("%Y-%m-%d"),
            "symbols_analyzed": list(results.keys()),
            "global_sentiment": global_sentiment,
            "counts": {
                "bullish": bullish,
                "bearish": bearish,
                "neutral": neutral,
            },
            "results": {
                sym: {
                    "price": r.current_price,
                    "confidence": r.confidence["overall"],
                    "direction": r.confidence["direction"],
                    "risk": r.risk_level,
                    "key_insights": r.key_insights[:2],
                }
                for sym, r in results.items()
            },
        }

    # ─── Helpers ──────────────────────────────────────────────────

    @staticmethod
    def _pct_change(df: pd.DataFrame, start: int, end: int) -> float:
        """Compute percentage change between two indices."""
        try:
            return round(
                float((df['close'].iloc[end] - df['close'].iloc[start]) / df['close'].iloc[start] * 100),
                2,
            )
        except (IndexError, KeyError):
            return 0.0

    @staticmethod
    def _get_related_symbols(symbol: str) -> list[str]:
        """Get related symbols for correlation analysis."""
        if symbol in ("SPY", "QQQ", "IWM"):
            return ["SPY", "QQQ", "IWM", "GLD", "TLT"]
        if symbol in ("GLD", "SLV"):
            return ["GLD", "SLV", "SPY", "TLT"]
        if symbol in ("XLK", "XLV", "XLF", "XLE"):
            return ["SPY", "QQQ", symbol, "XLK", "XLF"]
        # Default: broad market comparison
        return ["SPY", "QQQ", "GLD", "TLT"]

    def _cycle_to_dict(self, cycle: CycleAnalysis) -> dict | None:
        """Convert CycleAnalysis to JSON-safe dict."""
        if cycle.primary_cycle is None:
            return None

        p = cycle.primary_cycle
        return {
            "primary_cycle": {
                "period_days": p.period_days,
                "strength": p.strength,
                "phase_position": p.phase_position,
                "phase_label": p.phase_label,
                "confidence": p.confidence,
                "next_turning_point": p.next_turning_point.isoformat() if p.next_turning_point else None,
            },
            "harmonics": [
                {
                    "period_days": h.period_days,
                    "strength": h.strength,
                    "confidence": h.confidence,
                }
                for h in cycle.harmonic_cycles[:5]
            ],
            "turning_points": cycle.turning_points,
            "overall_confidence": cycle.overall_confidence,
        }

    def _pattern_to_dict(self, pattern: PatternAnalysis) -> dict | None:
        """Convert PatternAnalysis to JSON-safe dict."""
        return {
            "current_pattern": pattern.current_pattern.value if pattern.current_pattern else None,
            "best_matches": [
                {
                    "type": m.pattern.pattern_type.value,
                    "symbol": m.pattern.symbol,
                    "similarity": m.similarity,
                    "price_change_pct": m.pattern.price_change_pct,
                    "duration_days": m.pattern.duration_days,
                }
                for m in pattern.best_matches[:5]
            ],
            "total_catalogued": pattern.pattern_count,
            "average_forward_return": pattern.average_forward_return,
        }

    def _correlation_to_dict(self, corr: CorrelationAnalysis) -> dict:
        """Convert CorrelationAnalysis to JSON-safe dict."""
        return {
            "top_correlations": [
                {
                    "symbol": c.symbol_b,
                    "correlation": c.correlation,
                    "strength": c.strength,
                    "direction": c.direction,
                }
                for c in corr.top_correlations
            ],
            "divergence_signals": corr.divergence_signals,
            "overall_sentiment": corr.overall_sentiment,
        }

    def _generate_insights(
        self,
        cycle: CycleAnalysis,
        pattern: PatternAnalysis,
        correlation: Optional[CorrelationAnalysis],
        confidence: ConfidenceReport,
    ) -> list[str]:
        """Generate human-readable key insights."""
        insights = []

        # Cycle insight
        if cycle.primary_cycle:
            p = cycle.primary_cycle
            insights.append(
                f"Cycle analysis shows {p.phase_label.replace('_', ' ')} phase "
                f"({p.period_days:.0f}-day cycle at {p.strength:.0%} strength)"
            )

        # Pattern insight
        if pattern.current_pattern:
            insights.append(
                f"Current pattern: {pattern.current_pattern.value.replace('_', ' ')}"
            )
        if pattern.best_matches:
            top = pattern.best_matches[0]
            insights.append(
                f"Best historical analog: {top.pattern.pattern_type.value} "
                f"(similarity: {top.similarity:.0%}, "
                f"historical return: {top.pattern.price_change_pct:+.1f}%)"
            )

        # Correlation insight
        if correlation:
            insights.append(
                f"Market sentiment: {correlation.overall_sentiment} "
                f"({len(correlation.top_correlations)} correlated pairs)"
            )

        # Risk insight
        insights.append(
            f"Risk level: {confidence.risk_level} | "
            f"Overall confidence: {confidence.overall_confidence:.0%}"
        )

        return insights

    def _empty_analysis(self, symbol: str) -> FullAnalysis:
        """Return empty analysis when data fetch fails."""
        return FullAnalysis(
            symbol=symbol.upper(),
            timestamp=datetime.now().isoformat(),
            current_price=0.0,
            price_change_1d=0.0,
            price_change_5d=0.0,
            price_change_20d=0.0,
            cycle_analysis=None,
            pattern_analysis=None,
            correlation_analysis=None,
            confidence={
                "overall": 0.0,
                "direction": "unknown",
                "risk_level": "unknown",
                "factors": [],
                "summary": f"No data available for {symbol}",
            },
            price_targets={},
            risk_level="unknown",
            key_insights=[f"No data available for {symbol}"],
        )

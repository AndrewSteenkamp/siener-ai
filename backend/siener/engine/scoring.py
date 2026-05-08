"""
Confidence Scorer — Multi-Factor Weighting System.

Combines signals from:
- Cycle analysis (cycle position, strength)
- Pattern matching (pattern similarity, forward return)
- Correlation (market alignment, divergence signals)
- Technical factors (momentum, volume, volatility)
- Sentiment (news, social media)

Produces a transparent, weighted confidence score — NOT a black box.
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import numpy as np
import pandas as pd

# Import our engine types
from .cycles import CycleAnalysis, CycleResult
from .patterns import PatternAnalysis, PatternMatch
from .correlation import CorrelationAnalysis

logger = logging.getLogger(__name__)


@dataclass
class FactorScore:
    """Score for a single analysis factor."""
    name: str
    score: float        # 0.0-1.0
    weight: float       # how much this factor matters
    confidence: float   # how confident we are in this factor's signal
    explanation: str    # human-readable explanation


@dataclass
class ConfidenceReport:
    """Complete confidence report with all factors."""
    symbol: str
    analysis_date: datetime
    overall_confidence: float
    direction: str       # "bullish", "bearish", "neutral"
    factors: list[FactorScore]
    price_targets: dict[str, dict]  # {"7_day": {"target": 165, "confidence": 0.78}}
    risk_level: str
    summary: str


class ConfidenceScorer:
    """
    Multi-factor confidence scoring.

    Weights are transparent and configurable. No neural net black box.
    """

    # Default factor weights (sum = 1.0)
    DEFAULT_WEIGHTS = {
        "cycle": 0.30,         # ECM cycle position (Armstrong's core)
        "pattern": 0.25,       # Pattern matching similarity
        "correlation": 0.15,   # Cross-market correlation
        "momentum": 0.15,      # Price momentum
        "volatility": 0.10,    # Risk assessment
        "sentiment": 0.05,     # External sentiment (future: news/social)
    }

    def __init__(self, weights: dict[str, float] | None = None):
        self.weights = weights or self.DEFAULT_WEIGHTS

    def score(
        self,
        symbol: str,
        df: pd.DataFrame,
        cycle_analysis: Optional[CycleAnalysis] = None,
        pattern_analysis: Optional[PatternAnalysis] = None,
        correlation_analysis: Optional[CorrelationAnalysis] = None,
    ) -> ConfidenceReport:
        """
        Generate a full confidence report combining all available factors.

        Args:
            symbol: Ticker symbol
            df: OHLCV DataFrame
            cycle_analysis: Cycle detection results
            pattern_analysis: Pattern matching results
            correlation_analysis: Correlation results

        Returns:
            ConfidenceReport with overall score and factor breakdown
        """
        factors = []

        # Factor 1: Cycle Analysis (30% weight)
        if cycle_analysis and cycle_analysis.primary_cycle:
            cycle_score = self._score_cycle(cycle_analysis)
            factors.append(cycle_score)
        else:
            factors.append(FactorScore(
                name="cycle", score=0.5, weight=self.weights["cycle"],
                confidence=0.3, explanation="Insufficient cycle data",
            ))

        # Factor 2: Pattern Matching (25% weight)
        if pattern_analysis and pattern_analysis.best_matches:
            pattern_score = self._score_pattern(pattern_analysis)
            factors.append(pattern_score)
        else:
            factors.append(FactorScore(
                name="pattern", score=0.5, weight=self.weights["pattern"],
                confidence=0.3, explanation="No pattern matches found",
            ))

        # Factor 3: Correlation (15% weight)
        if correlation_analysis:
            corr_score = self._score_correlation(correlation_analysis)
            factors.append(corr_score)
        else:
            factors.append(FactorScore(
                name="correlation", score=0.5, weight=self.weights["correlation"],
                confidence=0.3, explanation="No correlation data",
            ))

        # Factor 4: Price Momentum (15% weight)
        momentum_score = self._score_momentum(df)
        factors.append(momentum_score)

        # Factor 5: Volatility (10% weight)
        vol_score = self._score_volatility(df)
        factors.append(vol_score)

        # Factor 6: Sentiment placeholder (5% weight)
        factors.append(FactorScore(
            name="sentiment", score=0.5, weight=self.weights["sentiment"],
            confidence=0.3, explanation="Sentiment analysis not yet active",
        ))

        # Compute weighted overall score
        overall, direction = self._compute_overall(factors)

        # Generate price targets
        targets = self._generate_targets(df, cycle_analysis, pattern_analysis, overall)

        # Risk assessment
        risk = self._assess_risk(vol_score.score, overall)

        # Summary
        summary = self._generate_summary(symbol, direction, overall, factors)

        return ConfidenceReport(
            symbol=symbol,
            analysis_date=datetime.now(),
            overall_confidence=round(overall, 4),
            direction=direction,
            factors=factors,
            price_targets=targets,
            risk_level=risk,
            summary=summary,
        )

    # ─── Factor Scorers ───────────────────────────────────────────

    def _score_cycle(self, analysis: CycleAnalysis) -> FactorScore:
        """Score based on cycle position and clarity."""
        primary = analysis.primary_cycle
        if primary is None:
            return FactorScore(
                name="cycle", score=0.5, weight=self.weights["cycle"],
                confidence=0.3, explanation="No dominant cycle detected",
            )

        # Score based on cycle strength and clarity
        strength_score = primary.strength
        confidence = primary.confidence

        # Phase bias: early expansion = bullish, late contraction = bearish
        phase = primary.phase_label
        if phase in ("trough", "early_expansion"):
            phase_bias = 0.7  # bullish bias
        elif phase in ("peak", "contraction"):
            phase_bias = 0.3  # bearish bias
        else:
            phase_bias = 0.5  # neutral

        score = strength_score * 0.6 + phase_bias * 0.4

        # Boost if ECM-aligned
        ecm_aligned = any(
            abs(primary.period_days / h - 1.0) < 0.15
            for h in [3141, 1047, 349]
        ) if hasattr(self, '_ecm_check') else False

        return FactorScore(
            name="cycle",
            score=round(score, 4),
            weight=self.weights["cycle"],
            confidence=round(confidence, 4),
            explanation=(
                f"Primary cycle: {primary.period_days:.0f} days, "
                f"phase: {phase}, strength: {strength_score:.2f}"
            ),
        )

    def _score_pattern(self, analysis: PatternAnalysis) -> FactorScore:
        """Score based on pattern matches."""
        if not analysis.best_matches:
            return FactorScore(
                name="pattern", score=0.5, weight=self.weights["pattern"],
                confidence=0.3, explanation="No pattern matches",
            )

        top_match = analysis.best_matches[0]
        similarity = top_match.similarity

        # Forward return of historical analogs
        forward = analysis.average_forward_return
        if forward > 5:
            pattern_bias = 0.8
        elif forward > 0:
            pattern_bias = 0.6
        elif forward > -5:
            pattern_bias = 0.4
        else:
            pattern_bias = 0.2

        # Multiple matches with same direction = higher confidence
        match_count = len(analysis.best_matches)
        count_bonus = min(match_count / 5.0, 1.0) * 0.1

        score = similarity * 0.6 + pattern_bias * 0.3 + count_bonus
        confidence = similarity * 0.7 + min(match_count / 3.0, 1.0) * 0.3

        return FactorScore(
            name="pattern",
            score=round(min(score, 1.0), 4),
            weight=self.weights["pattern"],
            confidence=round(min(confidence, 1.0), 4),
            explanation=(
                f"Best match: {top_match.pattern.pattern_type.value} "
                f"(similarity: {similarity:.2f}), "
                f"{match_count} matches, avg fwd return: {forward:.1f}%"
            ),
        )

    def _score_correlation(self, analysis: CorrelationAnalysis) -> FactorScore:
        """Score based on cross-market correlation and sentiment."""
        if analysis.overall_sentiment == "bullish":
            corr_bias = 0.7
        elif analysis.overall_sentiment == "bearish":
            corr_bias = 0.3
        else:
            corr_bias = 0.5

        confidence = 0.5
        if analysis.capital_flow:
            confidence = analysis.capital_flow.intensity

        # Divergence signals reduce confidence
        if analysis.divergence_signals:
            confidence *= 0.8

        return FactorScore(
            name="correlation",
            score=round(corr_bias, 4),
            weight=self.weights["correlation"],
            confidence=round(confidence, 4),
            explanation=(
                f"Market sentiment: {analysis.overall_sentiment}, "
                f"{len(analysis.top_correlations)} correlated pairs found"
            ),
        )

    def _score_momentum(self, df: pd.DataFrame) -> FactorScore:
        """Score based on price momentum across multiple timeframes."""
        if df.empty or len(df) < 50 or 'close' not in df.columns:
            return FactorScore(
                name="momentum", score=0.5, weight=self.weights["momentum"],
                confidence=0.3, explanation="Insufficient data",
            )

        closes = df['close']

        # Multi-timeframe momentum
        short_ret = (closes.iloc[-1] - closes.iloc[-5]) / closes.iloc[-5] if len(closes) >= 5 else 0
        med_ret = (closes.iloc[-1] - closes.iloc[-20]) / closes.iloc[-20] if len(closes) >= 20 else 0
        long_ret = (closes.iloc[-1] - closes.iloc[-50]) / closes.iloc[-50] if len(closes) >= 50 else 0

        # Weighted composite: short term matters most
        momentum = short_ret * 0.5 + med_ret * 0.3 + long_ret * 0.2

        # Convert to 0-1 score: 0% return = 0.5, ±10% = extremes
        score = 0.5 + np.clip(momentum / 0.15, -0.5, 0.5)

        confidence = 0.7  # momentum is generally reliable

        return FactorScore(
            name="momentum",
            score=round(float(score), 4),
            weight=self.weights["momentum"],
            confidence=confidence,
            explanation=(
                f"Short: {short_ret*100:.1f}%, Med: {med_ret*100:.1f}%, "
                f"Long: {long_ret*100:.1f}%"
            ),
        )

    def _score_volatility(self, df: pd.DataFrame) -> FactorScore:
        """Score based on volatility (higher vol = lower confidence)."""
        if df.empty or len(df) < 20 or 'close' not in df.columns:
            return FactorScore(
                name="volatility", score=0.5, weight=self.weights["volatility"],
                confidence=0.3, explanation="Insufficient data",
            )

        returns = df['close'].pct_change().dropna()
        vol = returns.std()

        # Annualized vol estimate (assuming daily data)
        ann_vol = vol * np.sqrt(252)

        # Map volatility to score: low vol = higher stability score
        if ann_vol < 0.15:
            score = 0.8   # very stable
            explanation = f"Low volatility ({ann_vol*100:.1f}% ann)"
        elif ann_vol < 0.30:
            score = 0.6   # moderate
            explanation = f"Moderate volatility ({ann_vol*100:.1f}% ann)"
        elif ann_vol < 0.50:
            score = 0.4   # elevated
            explanation = f"Elevated volatility ({ann_vol*100:.1f}% ann)"
        else:
            score = 0.2   # extreme
            explanation = f"Extreme volatility ({ann_vol*100:.1f}% ann)"

        return FactorScore(
            name="volatility",
            score=round(score, 4),
            weight=self.weights["volatility"],
            confidence=0.6,
            explanation=explanation,
        )

    # ─── Composite Scoring ────────────────────────────────────────

    def _compute_overall(
        self, factors: list[FactorScore]
    ) -> tuple[float, str]:
        """Compute weighted overall score and direction."""
        if not factors:
            return 0.5, "neutral"

        total_weight = sum(f.weight for f in factors)
        if total_weight == 0:
            return 0.5, "neutral"

        weighted_sum = sum(f.score * f.weight for f in factors)
        overall = weighted_sum / total_weight

        if overall > 0.6:
            direction = "bullish"
        elif overall < 0.4:
            direction = "bearish"
        else:
            direction = "neutral"

        return overall, direction

    def _generate_targets(
        self,
        df: pd.DataFrame,
        cycle_analysis: Optional[CycleAnalysis],
        pattern_analysis: Optional[PatternAnalysis],
        overall: float,
    ) -> dict[str, dict]:
        """Generate price targets based on analysis."""
        if df.empty or len(df) < 5 or 'close' not in df.columns:
            return {}

        current_price = float(df['close'].iloc[-1])

        # Base volatility estimate
        returns = df['close'].pct_change().dropna()
        daily_vol = returns.std()
        if daily_vol == 0:
            daily_vol = 0.01

        # Direction bias from overall score (0-1 maps to -1 to +1)
        direction = (overall - 0.5) * 2.0  # -1.0 to 1.0

        targets = {}
        for days, label in [(7, "7_day"), (30, "30_day"), (90, "90_day")]:
            expected_move = daily_vol * np.sqrt(days) * direction
            target = current_price * (1 + expected_move)
            # Confidence decays with time horizon
            confidence = max(0.3, overall * (1.0 - days / 300))

            targets[label] = {
                "target": round(target, 2),
                "confidence": round(confidence, 4),
            }

        return targets

    def _assess_risk(self, vol_score: float, overall: float) -> str:
        """Assess risk level."""
        if vol_score > 0.7:
            return "low"
        elif vol_score > 0.4:
            return "moderate"
        elif vol_score > 0.2:
            return "elevated"
        return "high"

    def _generate_summary(
        self,
        symbol: str,
        direction: str,
        overall: float,
        factors: list[FactorScore],
    ) -> str:
        """Generate a human-readable summary."""
        parts = [f"Siener analysis for {symbol}: {direction.upper()} "]

        # Key factor highlights
        key_factors = sorted(factors, key=lambda f: f.confidence, reverse=True)
        strongest = key_factors[0] if key_factors else None

        if strongest and strongest.confidence > 0.6:
            parts.append(f"(key factor: {strongest.name} at {strongest.confidence:.0%} confidence)")

        parts.append(f" | Overall confidence: {overall:.0%}")

        return "".join(parts)

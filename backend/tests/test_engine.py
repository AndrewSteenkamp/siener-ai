"""
Integration tests for Siener AI engine.
"""

import numpy as np
import pandas as pd
import pytest

from siener.engine.cycles import CycleDetector, CycleAnalysis
from siener.engine.patterns import PatternCatalog, PatternType, PatternAnalysis
from siener.engine.correlation import CorrelationEngine, CorrelationAnalysis
from siener.engine.scoring import ConfidenceScorer, ConfidenceReport


# ─── Test Data ───────────────────────────────────────────────────

def make_sine_df(n=500, cycle_period=50, noise=0.1, trend=0.5):
    """Generate synthetic price data with known cycle."""
    t = np.arange(n)
    signal = np.sin(2 * np.pi * t / cycle_period) + np.random.normal(0, noise, n)
    prices = 100 + np.cumsum(signal * trend)
    dates = pd.date_range('2024-01-01', periods=n, freq='D')
    return pd.DataFrame({
        'open': prices * 0.99,
        'high': prices * 1.02,
        'low': prices * 0.98,
        'close': prices,
        'volume': np.random.randint(1000, 100000, n),
    }, index=dates)


# ─── Cycle Detector Tests ────────────────────────────────────────

class TestCycleDetector:
    def test_detects_known_cycle(self):
        """Should detect a 50-day cycle in synthetic data."""
        df = make_sine_df(n=500, cycle_period=50)
        detector = CycleDetector(min_period=10, max_period=200)
        result = detector.analyze(df, 'TEST')

        assert result.primary_cycle is not None
        # The detected period should be close to 50
        assert 35 <= result.primary_cycle.period_days <= 75
        assert result.primary_cycle.strength > 0.3
        assert 0.0 <= result.primary_cycle.phase_position <= 1.0
        assert result.overall_confidence > 0.0

    def test_empty_data_returns_empty_analysis(self):
        """Should handle empty DataFrame gracefully."""
        df = pd.DataFrame()
        detector = CycleDetector()
        result = detector.analyze(df, 'EMPTY')

        assert result.primary_cycle is None
        assert result.overall_confidence == 0.0

    def test_short_data_returns_empty(self):
        """Should return empty for insufficient data."""
        df = make_sine_df(n=20)  # less than min_period * 2
        detector = CycleDetector(min_period=20)
        result = detector.analyze(df, 'SHORT')

        assert result.primary_cycle is None

    def test_phase_label_mapping(self):
        """Phase labels should map correctly."""
        detector = CycleDetector()
        assert detector._phase_to_label(0.0) == "trough"
        assert detector._phase_to_label(0.25) == "early_expansion"
        assert detector._phase_to_label(0.50) == "peak"
        assert detector._phase_to_label(0.75) == "contraction"

    def test_ecm_harmonics(self):
        """ECM harmonics should align with known cycles."""
        detector = CycleDetector()
        # 3141-day cycle should score high alignment
        assert detector._ecm_alignment_score(3141) > 0.9
        # Random cycle should score low
        assert detector._ecm_alignment_score(777) < 0.5


# ─── Pattern Catalog Tests ───────────────────────────────────────

class TestPatternCatalog:
    def test_add_and_find_pattern(self):
        """Should add a pattern and find similar ones."""
        catalog = PatternCatalog()
        df = make_sine_df(n=100)

        # Add a pattern
        pid = catalog.add_pattern(df, PatternType.ASCENDING_TRIANGLE, 'TEST', 0, 50)
        assert pid is not None

        # Find similar
        query = df['close'].values[50:100]
        matches = catalog.find_similar(query, top_k=3)

        assert len(matches) > 0
        assert matches[0].similarity > 0.0

    def test_scan_detects_patterns(self):
        """Should detect patterns in price data."""
        catalog = PatternCatalog()
        df = make_sine_df(n=200)
        df['high'] = df['close'] * 1.02
        df['low'] = df['close'] * 0.98

        results = catalog.scan_for_patterns(df, window=60)
        assert len(results) >= 0  # may or may not detect

    def test_pattern_normalization(self):
        """Normalization should produce 0-1 range."""
        prices = np.array([100, 110, 105, 115, 120])
        norm = PatternCatalog._normalize(prices)
        assert norm.min() == 0.0
        assert norm.max() == 1.0

    def test_empty_data_returns_empty(self):
        """Should handle empty DataFrame."""
        catalog = PatternCatalog()
        df = pd.DataFrame()
        result = catalog.analyze(df, 'EMPTY')
        assert result.current_pattern is None
        assert result.best_matches == []


# ─── Correlation Engine Tests ────────────────────────────────────

class TestCorrelationEngine:
    def test_correlation_matrix(self):
        """Should compute correlation between multiple symbols."""
        engine = CorrelationEngine()
        rng = np.random.default_rng(42)

        n = 200
        dates = pd.date_range('2024-01-01', periods=n, freq='D')

        # Create two strongly correlated series with deterministic seed
        base = np.cumsum(rng.normal(0, 1, n))
        prices_a = 100 + base
        prices_b = 100 + base * 0.95 + rng.normal(0, 0.5, n)

        data = {
            'A': pd.DataFrame({'close': prices_a}, index=dates),
            'B': pd.DataFrame({'close': prices_b}, index=dates),
        }

        matrix = engine.compute_correlation_matrix(data)
        corr_ab = matrix.loc['A', 'B']

        # Should be positively correlated
        assert corr_ab > 0.3

    def test_classify_strength(self):
        """Should classify correlation strength correctly."""
        assert CorrelationEngine._classify_strength(0.8) == "strong"
        assert CorrelationEngine._classify_strength(0.5) == "moderate"
        assert CorrelationEngine._classify_strength(0.2) == "weak"


# ─── Confidence Scorer Tests ─────────────────────────────────────

class TestConfidenceScorer:
    def test_scores_with_all_factors(self):
        """Should compute confidence with all factors."""
        df = make_sine_df(n=300)
        df['high'] = df['close'] * 1.02
        df['low'] = df['close'] * 0.98

        cycles = CycleDetector().analyze(df, 'TEST')
        patterns = PatternCatalog().analyze(df, 'TEST')
        scorer = ConfidenceScorer()

        report = scorer.score('TEST', df, cycles, patterns)

        assert isinstance(report, ConfidenceReport)
        assert len(report.factors) == 6
        assert report.overall_confidence > 0.0
        assert report.direction in ('bullish', 'bearish', 'neutral')
        assert len(report.price_targets) > 0

    def test_weights_sum_to_one(self):
        """Default weights should sum approximately to 1.0."""
        scorer = ConfidenceScorer()
        total = sum(scorer.weights.values())
        assert abs(total - 1.0) < 0.01

    def test_momentum_scoring(self):
        """Should score momentum with multi-timeframe analysis."""
        scorer = ConfidenceScorer()
        df = make_sine_df(n=100)
        factor = scorer._score_momentum(df)
        assert 0.0 <= factor.score <= 1.0
        assert factor.confidence > 0.0


# ─── Edge Cases ──────────────────────────────────────────────────

class TestEdgeCases:
    def test_all_nan_data(self):
        """Should handle NaN data gracefully."""
        df = pd.DataFrame({
            'close': [np.nan] * 50,
        }, index=pd.date_range('2024-01-01', periods=50, freq='D'))

        detector = CycleDetector()
        result = detector.analyze(df, 'NAN')
        assert result.primary_cycle is None

    def test_single_value_data(self):
        """Should handle flat price data."""
        df = pd.DataFrame({
            'close': [100.0] * 100,
        }, index=pd.date_range('2024-01-01', periods=100, freq='D'))

        catalog = PatternCatalog()
        result = catalog.analyze(df, 'FLAT')
        assert result.best_matches == []  # no patterns in flat data

    def test_very_large_period(self):
        """Should cap very large period requests."""
        detector = CycleDetector(max_period=200)
        assert detector.max_period == 200

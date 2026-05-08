"""
Pattern Catalog — Market Pattern Recognition.

Catalogs and matches market patterns using:
- Dynamic Time Warping (DTW) for pattern similarity
- Pattern segmentation (M-shape, W-shape, cup-handle, etc.)
- Historical analog finding (given current action, find past matches)
- Pattern database with metadata

Core insight from Armstrong: patterns in wheat = patterns in stocks because
the common link is human behavior, not the underlying instrument.
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


class PatternType(str, Enum):
    """Known market pattern types."""
    M_TOP = "m_top"
    W_BOTTOM = "w_bottom"
    CUP_HANDLE = "cup_handle"
    HEAD_SHOULDERS = "head_shoulders"
    DOUBLE_TOP = "double_top"
    DOUBLE_BOTTOM = "double_bottom"
    ASCENDING_TRIANGLE = "ascending_triangle"
    DESCENDING_TRIANGLE = "descending_triangle"
    WEDGE_RISING = "wedge_rising"
    WEDGE_FALLING = "wedge_falling"
    CHANNEL = "channel"
    BREAKOUT = "breakout"
    REVERSAL = "reversal"
    CONSOLIDATION = "consolidation"
    UNKNOWN = "unknown"


@dataclass
class Pattern:
    """A cataloged market pattern."""
    id: str
    pattern_type: PatternType
    symbol: str
    start_date: str
    end_date: str
    duration_days: int
    price_change_pct: float
    volume_profile: str  # "increasing", "decreasing", "spike", "flat"
    data: np.ndarray     # normalized price data
    metadata: dict = field(default_factory=dict)


@dataclass
class PatternMatch:
    """A pattern match result."""
    pattern: Pattern
    similarity: float           # 0.0-1.0 DTW distance normalized
    match_start_idx: int
    match_end_idx: int
    forward_projection: Optional[np.ndarray] = None  # what happened after


@dataclass
class PatternAnalysis:
    """Complete pattern analysis for a symbol."""
    symbol: str
    analysis_date: datetime
    current_pattern: Optional[PatternType]
    best_matches: list[PatternMatch]
    pattern_count: int          # total patterns in catalog
    average_forward_return: float


class PatternCatalog:
    """
    Catalogs and matches market patterns.

    Uses DTW (Dynamic Time Warping) for shape-based pattern matching
    rather than exact price matching. Normalizes for amplitude and time
    distortion so patterns match based on SHAPE not absolute values.
    """

    def __init__(self, max_patterns: int = 100000):
        """
        Args:
            max_patterns: Maximum patterns to store (Armstrong has 100K+)
        """
        self.max_patterns = max_patterns
        self.patterns: dict[str, Pattern] = {}
        self._dtaidistance_available = False

        # Try to import dtaidistance for faster DTW
        try:
            from dtaidistance import dtw
            self._dtw = dtw
            self._dtaidistance_available = True
        except ImportError:
            logger.info("dtaidistance not available, using numpy DTW fallback")
            self._dtaidistance_available = False

    def add_pattern(
        self,
        df: pd.DataFrame,
        pattern_type: PatternType,
        symbol: str,
        start_idx: int,
        end_idx: int,
        metadata: dict | None = None,
    ) -> Optional[str]:
        """
        Add a pattern to the catalog from price data.

        Args:
            df: DataFrame with 'close' column
            pattern_type: Type of pattern
            symbol: Ticker symbol
            start_idx: Start index in df
            end_idx: End index in df
            metadata: Additional metadata

        Returns:
            Pattern ID if added, None if catalog full or invalid
        """
        if len(self.patterns) >= self.max_patterns:
            return None

        if end_idx <= start_idx or start_idx < 0:
            return None

        segment = df.iloc[start_idx:end_idx]
        if segment.empty or 'close' not in segment.columns:
            return None

        prices = segment['close'].values
        if len(prices) < 5:
            return None

        # Normalize to 0-1 range
        norm_prices = self._normalize(prices)

        # Compute metadata
        price_change = (prices[-1] - prices[0]) / prices[0] * 100
        duration = end_idx - start_idx
        volume_profile = self._classify_volume(segment)

        pattern_id = f"{symbol}_{pattern_type.value}_{start_idx}_{end_idx}"

        pattern = Pattern(
            id=pattern_id,
            pattern_type=pattern_type,
            symbol=symbol,
            start_date=str(df.index[start_idx])[:10] if hasattr(df.index[start_idx], 'strftime') else str(df.index[start_idx]),
            end_date=str(df.index[end_idx - 1])[:10] if hasattr(df.index[end_idx - 1], 'strftime') else str(df.index[end_idx - 1]),
            duration_days=duration,
            price_change_pct=round(price_change, 2),
            volume_profile=volume_profile,
            data=norm_prices,
            metadata=metadata or {},
        )

        self.patterns[pattern_id] = pattern
        return pattern_id

    def find_similar(
        self,
        query_prices: np.ndarray,
        top_k: int = 5,
        min_similarity: float = 0.4,
    ) -> list[PatternMatch]:
        """
        Find patterns similar to the query price series.

        Args:
            query_prices: Normalized price array to match against
            top_k: Number of best matches to return
            min_similarity: Minimum similarity threshold

        Returns:
            List of PatternMatch sorted by similarity (best first)
        """
        query_norm = self._normalize(query_prices)

        matches = []
        for pattern in self.patterns.values():
            similarity = self._compute_similarity(query_norm, pattern.data)
            if similarity >= min_similarity:
                matches.append(PatternMatch(
                    pattern=pattern,
                    similarity=round(similarity, 4),
                    match_start_idx=0,
                    match_end_idx=len(pattern.data),
                ))

        matches.sort(key=lambda m: m.similarity, reverse=True)
        return matches[:top_k]

    def scan_for_patterns(
        self, df: pd.DataFrame, window: int = 20
    ) -> list[dict]:
        """
        Scan recent price action for known pattern formations.

        Args:
            df: DataFrame with OHLCV data
            window: Lookback window in bars

        Returns:
            List of detected patterns with confidence scores
        """
        if df.empty or len(df) < window:
            return []

        recent = df.iloc[-window:]
        closes = recent['close'].values
        highs = recent['high'].values if 'high' in recent.columns else closes
        lows = recent['low'].values if 'low' in recent.columns else closes

        results = []

        # Check for each pattern type
        if self._is_double_top(highs, closes):
            results.append({"type": PatternType.DOUBLE_TOP, "confidence": 0.7, "window": window})
        if self._is_double_bottom(lows, closes):
            results.append({"type": PatternType.DOUBLE_BOTTOM, "confidence": 0.7, "window": window})
        if self._is_head_shoulders(highs):
            results.append({"type": PatternType.HEAD_SHOULDERS, "confidence": 0.65, "window": window})
        if self._is_ascending_triangle(highs, lows):
            results.append({"type": PatternType.ASCENDING_TRIANGLE, "confidence": 0.6, "window": window})
        if self._is_descending_triangle(highs, lows):
            results.append({"type": PatternType.DESCENDING_TRIANGLE, "confidence": 0.6, "window": window})
        if self._is_consolidation(closes):
            results.append({"type": PatternType.CONSOLIDATION, "confidence": 0.75, "window": window})

        return results

    def analyze(
        self,
        df: pd.DataFrame,
        symbol: str = "UNKNOWN",
        lookback: int = 60,
    ) -> PatternAnalysis:
        """
        Full pattern analysis: detect current pattern, find historical analogs.

        Args:
            df: DataFrame with price data
            symbol: Ticker symbol
            lookback: Number of recent bars to analyze

        Returns:
            PatternAnalysis with current pattern and best historical matches
        """
        if df.empty or len(df) < lookback:
            return PatternAnalysis(
                symbol=symbol,
                analysis_date=datetime.now(),
                current_pattern=None,
                best_matches=[],
                pattern_count=len(self.patterns),
                average_forward_return=0.0,
            )

        recent = df.iloc[-lookback:]
        recent_prices = recent['close'].values

        # Detect current pattern
        detected = self.scan_for_patterns(df)
        current = detected[0]["type"] if detected else None

        # Find historical analogs
        matches = self.find_similar(recent_prices, top_k=5)

        # Compute average forward return of matches
        avg_forward = 0.0
        if matches:
            forward_returns = [
                m.pattern.price_change_pct for m in matches
                if m.pattern.price_change_pct != 0
            ]
            if forward_returns:
                avg_forward = float(np.mean(forward_returns))

        return PatternAnalysis(
            symbol=symbol,
            analysis_date=datetime.now(),
            current_pattern=current,
            best_matches=matches,
            pattern_count=len(self.patterns),
            average_forward_return=round(avg_forward, 2),
        )

    # ─── DTW Similarity ───────────────────────────────────────────

    def _compute_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """
        Compute pattern similarity using DTW distance.
        Normalized so 1.0 = identical, 0.0 = completely different.
        """
        if self._dtaidistance_available:
            distance = self._dtw.distance(a, b)
        else:
            distance = self._numpy_dtw(a, b)

        # Normalize: similarity = 1 / (1 + distance / max_len)
        max_len = max(len(a), len(b))
        normalized_distance = distance / max(max_len, 1)
        similarity = 1.0 / (1.0 + normalized_distance)

        return round(float(similarity), 4)

    @staticmethod
    def _numpy_dtw(a: np.ndarray, b: np.ndarray) -> float:
        """
        Pure numpy DTW implementation (fallback when dtaidistance unavailable).
        """
        n, m = len(a), len(b)
        dtw_matrix = np.full((n + 1, m + 1), np.inf)
        dtw_matrix[0, 0] = 0

        for i in range(1, n + 1):
            for j in range(1, m + 1):
                cost = abs(a[i - 1] - b[j - 1])
                dtw_matrix[i, j] = cost + min(
                    dtw_matrix[i - 1, j],      # insertion
                    dtw_matrix[i, j - 1],      # deletion
                    dtw_matrix[i - 1, j - 1],  # match
                )

        return float(dtw_matrix[n, m])

    # ─── Normalization ────────────────────────────────────────────

    @staticmethod
    def _normalize(prices: np.ndarray) -> np.ndarray:
        """Normalize prices to 0-1 range."""
        p_min, p_max = prices.min(), prices.max()
        if p_max - p_min < 1e-10:
            return np.zeros_like(prices)
        return (prices - p_min) / (p_max - p_min)

    # ─── Volume Classification ────────────────────────────────────

    @staticmethod
    def _classify_volume(segment: pd.DataFrame) -> str:
        """Classify volume profile of a segment."""
        if 'volume' not in segment.columns:
            return "unknown"

        vol = segment['volume'].values
        if len(vol) < 5:
            return "unknown"

        first_half = vol[:len(vol) // 2].mean()
        second_half = vol[len(vol) // 2:].mean()

        if second_half > first_half * 1.3:
            return "increasing"
        elif second_half < first_half * 0.7:
            return "decreasing"
        elif vol.max() > vol.mean() * 2:
            return "spike"
        else:
            return "flat"

    # ─── Pattern Detection Rules ──────────────────────────────────

    @staticmethod
    def _is_double_top(highs: np.ndarray, closes: np.ndarray) -> bool:
        """Detect double top pattern."""
        if len(highs) < 15:
            return False
        mid = len(highs) // 2
        left_max = highs[:mid].max()
        right_max = highs[mid:].max()
        valley = closes[mid - 3:mid + 3].min()
        # Two peaks at similar levels with valley between
        return (
            abs(left_max - right_max) / max(left_max, 1e-10) < 0.03 and
            valley < left_max * 0.95
        )

    @staticmethod
    def _is_double_bottom(lows: np.ndarray, closes: np.ndarray) -> bool:
        """Detect double bottom pattern."""
        if len(lows) < 15:
            return False
        mid = len(lows) // 2
        left_min = lows[:mid].min()
        right_min = lows[mid:].min()
        peak = closes[mid - 3:mid + 3].max()
        return (
            abs(left_min - right_min) / max(left_min, 1e-10) < 0.03 and
            peak > left_min * 1.05
        )

    @staticmethod
    def _is_head_shoulders(highs: np.ndarray) -> bool:
        """Detect head and shoulders pattern."""
        if len(highs) < 20:
            return False
        third = len(highs) // 3
        left_shoulder = highs[:third].max()
        head = highs[third:2 * third].max()
        right_shoulder = highs[2 * third:].max()
        return (
            head > left_shoulder and
            head > right_shoulder and
            abs(left_shoulder - right_shoulder) / max(left_shoulder, 1e-10) < 0.05
        )

    @staticmethod
    def _is_ascending_triangle(highs: np.ndarray, lows: np.ndarray) -> bool:
        """Detect ascending triangle."""
        if len(highs) < 15 or len(lows) < 15:
            return False
        high_std = highs[-10:].std()
        low_mean = lows[-10:].mean()
        low_first = lows[:5].mean()
        return high_std < highs[-10:].mean() * 0.02 and low_mean > low_first * 1.02

    @staticmethod
    def _is_descending_triangle(highs: np.ndarray, lows: np.ndarray) -> bool:
        """Detect descending triangle."""
        if len(highs) < 15 or len(lows) < 15:
            return False
        high_mean = highs[-10:].mean()
        high_first = highs[:5].mean()
        low_std = lows[-10:].std()
        return high_mean < high_first * 0.98 and low_std < lows[-10:].mean() * 0.02

    @staticmethod
    def _is_consolidation(closes: np.ndarray) -> bool:
        """Detect price consolidation (low volatility range)."""
        if len(closes) < 15:
            return False
        price_range = closes.max() - closes.min()
        avg_price = closes.mean()
        return price_range / max(avg_price, 1e-10) < 0.05

"""
Correlation Engine — Cross-Asset & Cross-Domain Analysis.

Detects relationships between:
- Markets (stocks, ETFs, forex, crypto, commodities)
- Sectors (rotation detection)
- Geopolitical events and market movement
- Climate/weather impact on commodities

Core insight: everything is connected. Markets move together.
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import numpy as np
import pandas as pd
from scipy import stats

logger = logging.getLogger(__name__)


@dataclass
class CorrelationPair:
    """Correlation between two symbols."""
    symbol_a: str
    symbol_b: str
    correlation: float         # -1.0 to 1.0 Pearson
    p_value: float
    lag_days: int              # optimal lag (a leads b by N days)
    strength: str              # "strong", "moderate", "weak"
    direction: str             # "positive", "negative", "neutral"


@dataclass
class SectorRotation:
    """Sector rotation signal."""
    rotating_into: list[str]
    rotating_out_of: list[str]
    rotation_strength: float
    momentum_sectors: list[str]
    defensive_sectors: list[str]


@dataclass
class CapitalFlow:
    """Capital flow analysis."""
    direction: str             # "risk_on", "risk_off", "neutral"
    intensity: float           # 0.0-1.0
    regional_flows: dict[str, str]
    dominant_flow: str


@dataclass
class CorrelationAnalysis:
    """Complete correlation analysis."""
    symbol: str
    analysis_date: datetime
    top_correlations: list[CorrelationPair]
    divergence_signals: list[dict]
    sector_rotation: Optional[SectorRotation]
    capital_flow: Optional[CapitalFlow]
    overall_sentiment: str


class CorrelationEngine:
    """
    Cross-asset and cross-domain correlation analysis.
    """

    # Sector ETFs for rotation analysis
    SECTORS = {
        "Technology": "XLK",
        "Healthcare": "XLV",
        "Financials": "XLF",
        "Energy": "XLE",
        "Consumer Discretionary": "XLY",
        "Consumer Staples": "XLP",
        "Industrials": "XLI",
        "Materials": "XLB",
        "Utilities": "XLU",
        "Real Estate": "XLRE",
    }

    # Risk-on / risk-off indicators
    RISK_ON = ["SPY", "QQQ", "IWM", "BTC-USD", "HYG"]
    RISK_OFF = ["GLD", "TLT", "VIX", "USD-JPY", "SHY"]

    def __init__(self):
        self.correlation_cache: dict[str, pd.DataFrame] = {}

    def compute_correlation_matrix(
        self,
        data: dict[str, pd.DataFrame],
        method: str = "pearson",
    ) -> pd.DataFrame:
        """
        Compute correlation matrix for multiple symbols.

        Args:
            data: Dict of symbol -> DataFrame with 'close' column
            method: 'pearson' or 'spearman'

        Returns:
            DataFrame with correlation coefficients
        """
        returns = {}
        for symbol, df in data.items():
            if df.empty or 'close' not in df.columns:
                continue
            returns[symbol] = df['close'].pct_change().dropna()

        if len(returns) < 2:
            return pd.DataFrame()

        returns_df = pd.DataFrame(returns)
        if method == "spearman":
            return returns_df.corr(method="spearman")
        return returns_df.corr()

    def find_top_correlations(
        self,
        target: str,
        matrix: pd.DataFrame,
        top_n: int = 5,
    ) -> list[CorrelationPair]:
        """
        Find symbols most correlated with the target.

        Args:
            target: Target symbol
            matrix: Correlation matrix
            top_n: Number of top results

        Returns:
            List of CorrelationPair sorted by absolute correlation
        """
        if target not in matrix.columns:
            return []

        corr_series = matrix[target].drop(target, errors='ignore')
        corr_series = corr_series.dropna()

        # Sort by absolute correlation
        corr_series = corr_series.reindex(
            corr_series.abs().sort_values(ascending=False).index
        )

        results = []
        for symbol, corr in corr_series.head(top_n).items():
            strength = self._classify_strength(abs(corr))
            direction = "positive" if corr > 0.1 else ("negative" if corr < -0.1 else "neutral")
            results.append(CorrelationPair(
                symbol_a=target,
                symbol_b=symbol,
                correlation=round(float(corr), 4),
                p_value=0.0,  # would need original data for actual p-value
                lag_days=0,
                strength=strength,
                direction=direction,
            ))

        return results

    def detect_divergences(
        self,
        matrix: pd.DataFrame,
        threshold: float = 0.3,
    ) -> list[dict]:
        """
        Detect pairs that should be correlated but aren't (divergence).

        A divergence signals potential mean reversion or structural change.
        """
        divergences = []

        # Look for normally correlated pairs that have broken
        symbols = list(matrix.columns)
        for i, sym_a in enumerate(symbols):
            for sym_b in symbols[i + 1:]:
                corr = matrix.loc[sym_a, sym_b]
                if pd.isna(corr):
                    continue

                # Check for weak correlation where strong is expected
                # (e.g., SPY and QQQ should be highly correlated)
                if self._expected_high_correlation(sym_a, sym_b) and abs(corr) < threshold:
                    divergences.append({
                        "symbols": [sym_a, sym_b],
                        "correlation": round(float(corr), 4),
                        "divergence_strength": round(float(1.0 - abs(corr)), 4),
                        "signal": "potential_reversion",
                    })

        return divergences

    def analyze_sector_rotation(
        self,
        sector_data: dict[str, pd.DataFrame],
        lookback: int = 20,
    ) -> Optional[SectorRotation]:
        """
        Detect sector rotation by comparing recent momentum.

        Args:
            sector_data: Dict of sector_name -> DataFrame with 'close'
            lookback: Days to analyze for momentum

        Returns:
            SectorRotation with rotating into/out of sectors
        """
        if not sector_data:
            return None

        momentum = {}
        for sector, df in sector_data.items():
            if df.empty or len(df) < lookback or 'close' not in df.columns:
                continue
            recent = df['close'].iloc[-lookback:]
            if len(recent) < 5:
                continue
            momentum[sector] = (recent.iloc[-1] - recent.iloc[0]) / recent.iloc[0]

        if not momentum:
            return None

        sorted_momentum = sorted(momentum.items(), key=lambda x: x[1], reverse=True)

        top_3 = [s[0] for s in sorted_momentum[:3]]
        bottom_3 = [s[0] for s in sorted_momentum[-3:]]

        # Defensive sectors
        defensive = ["Utilities", "Consumer Staples", "Healthcare"]

        rotation_strength = abs(sorted_momentum[0][1] - sorted_momentum[-1][1])

        return SectorRotation(
            rotating_into=top_3,
            rotating_out_of=bottom_3,
            rotation_strength=round(float(rotation_strength), 4),
            momentum_sectors=top_3,
            defensive_sectors=[s for s in top_3 if s in defensive],
        )

    def analyze_capital_flow(
        self,
        market_data: dict[str, pd.DataFrame],
        lookback: int = 10,
    ) -> Optional[CapitalFlow]:
        """
        Analyze capital flow direction (risk-on vs risk-off).

        Looks at relative performance of risk-on vs risk-off assets.
        """
        risk_on_returns = []
        risk_off_returns = []

        for sym, df in market_data.items():
            if df.empty or len(df) < lookback or 'close' not in df.columns:
                continue
            ret = (df['close'].iloc[-1] - df['close'].iloc[-lookback]) / df['close'].iloc[-lookback]

            if sym in self.RISK_ON:
                risk_on_returns.append(ret)
            elif sym in self.RISK_OFF:
                risk_off_returns.append(ret)

        if not risk_on_returns:
            return None

        avg_risk_on = np.mean(risk_on_returns)
        avg_risk_off = np.mean(risk_off_returns) if risk_off_returns else 0

        spread = avg_risk_on - avg_risk_off

        if spread > 0.02:
            direction = "risk_on"
        elif spread < -0.02:
            direction = "risk_off"
        else:
            direction = "neutral"

        intensity = min(abs(spread) * 10, 1.0)

        return CapitalFlow(
            direction=direction,
            intensity=round(float(intensity), 4),
            regional_flows={"us_markets": direction},
            dominant_flow="tech_concentration" if avg_risk_on > 0.01 else "defensive_rotation",
        )

    def analyze(
        self,
        target: str,
        market_data: dict[str, pd.DataFrame],
        sector_data: dict[str, pd.DataFrame] | None = None,
    ) -> CorrelationAnalysis:
        """
        Full correlation analysis for a target symbol.

        Args:
            target: Target symbol
            market_data: Dict of symbol -> DataFrame
            sector_data: Optional dict of sector -> DataFrame

        Returns:
            CorrelationAnalysis
        """
        matrix = self.compute_correlation_matrix(market_data)
        correlations = self.find_top_correlations(target, matrix)
        divergences = self.detect_divergences(matrix)
        rotation = self.analyze_sector_rotation(sector_data or {})
        flows = self.analyze_capital_flow(market_data)

        # Determine overall sentiment
        if flows and flows.direction == "risk_on":
            sentiment = "bullish"
        elif flows and flows.direction == "risk_off":
            sentiment = "bearish"
        else:
            sentiment = "neutral"

        return CorrelationAnalysis(
            symbol=target,
            analysis_date=datetime.now(),
            top_correlations=correlations,
            divergence_signals=divergences,
            sector_rotation=rotation,
            capital_flow=flows,
            overall_sentiment=sentiment,
        )

    # ─── Helpers ──────────────────────────────────────────────────

    @staticmethod
    def _classify_strength(abs_corr: float) -> str:
        if abs_corr > 0.7:
            return "strong"
        elif abs_corr > 0.4:
            return "moderate"
        return "weak"

    @staticmethod
    def _expected_high_correlation(a: str, b: str) -> bool:
        """Check if two symbols are expected to be highly correlated."""
        high_corr_pairs = [
            {"SPY", "QQQ"}, {"SPY", "IWM"}, {"QQQ", "XLK"},
            {"GLD", "SLV"}, {"TLT", "IEF"}, {"AAPL", "SPY"},
        ]
        pair = {a, b}
        return any(pair == expected for expected in high_corr_pairs)

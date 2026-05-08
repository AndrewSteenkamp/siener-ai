"""
Data Pipeline — Market Data Collection & Processing.

Wraps yfinance (from TradingAgents) with additional sources:
- yfinance for stocks, ETFs, forex
- FRED-style economic indicators
- Cache layer for performance
"""

import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import yfinance as yf

from ..config import settings

logger = logging.getLogger(__name__)


class DataCollector:
    """Collects and caches market data from multiple sources."""

    def __init__(self, cache_dir: str | None = None):
        self.cache_dir = Path(cache_dir or settings.data_cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def fetch(
        self,
        symbol: str,
        period: str = "2y",
        interval: str = "1d",
        use_cache: bool = True,
    ) -> pd.DataFrame:
        """
        Fetch price data for a symbol.

        Args:
            symbol: Ticker symbol (e.g., 'AAPL', 'SPY')
            period: yfinance period string
            interval: yfinance interval string
            use_cache: Whether to check/use cached data

        Returns:
            DataFrame with columns: open, high, low, close, volume
        """
        cache_path = self._cache_path(symbol, period, interval)

        if use_cache and cache_path.exists():
            df = pd.read_parquet(cache_path)
            if not df.empty and self._is_fresh(df):
                return df

        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)

            if not df.empty:
                # Normalize column names to lowercase
                df.columns = [c.lower() for c in df.columns]
                try:
                    df.to_parquet(cache_path)
                except Exception:
                    # Fallback to CSV if parquet unavailable
                    csv_path = cache_path.with_suffix('.csv')
                    df.to_csv(csv_path)

            return df

        except Exception as e:
            logger.warning(f"Failed to fetch {symbol}: {e}")

            # Return cached data if available (even if stale)
            if cache_path.exists():
                return pd.read_parquet(cache_path)

            return pd.DataFrame()

    def fetch_multi(
        self,
        symbols: list[str],
        period: str = "1y",
        interval: str = "1d",
    ) -> dict[str, pd.DataFrame]:
        """
        Fetch data for multiple symbols.

        Returns:
            Dict of symbol -> DataFrame
        """
        results = {}
        for sym in symbols:
            df = self.fetch(sym, period=period, interval=interval)
            if not df.empty:
                results[sym] = df
        return results

    def get_comparable_data(
        self,
        symbols: list[str],
        period: str = "1y",
        interval: str = "1d",
    ) -> pd.DataFrame:
        """
        Fetch data for multiple symbols and align them by date.
        Returns a DataFrame with symbol columns of closing prices.
        """
        prices = {}
        for sym in symbols:
            df = self.fetch(sym, period=period, interval=interval)
            if not df.empty:
                prices[sym] = df['close']

        if not prices:
            return pd.DataFrame()

        result = pd.DataFrame(prices)
        return result.dropna()

    def fetch_sector_data(self) -> dict[str, pd.DataFrame]:
        """Fetch data for all major sector ETFs."""
        sectors = {
            "Technology": "XLK",
            "Healthcare": "XLV",
            "Financials": "XLF",
            "Energy": "XLE",
            "Consumer Discretionary": "XLY",
            "Consumer Staples": "XLP",
            "Industrials": "XLI",
            "Materials": "XLB",
            "Utilities": "XLU",
        }
        return self.fetch_multi(list(sectors.values()), period="3mo")

    def fetch_risk_indicators(self) -> dict[str, pd.DataFrame]:
        """Fetch risk-on / risk-off indicator data."""
        symbols = ["SPY", "QQQ", "IWM", "GLD", "TLT", "VIX"]
        # VIX uses ^VIX
        data = self.fetch_multi(symbols, period="1mo")
        return data

    # ─── Cache Helpers ────────────────────────────────────────────

    def _cache_path(self, symbol: str, period: str, interval: str) -> Path:
        safe_symbol = symbol.replace("^", "").replace("/", "_")
        return self.cache_dir / f"{safe_symbol}_{period}_{interval}.parquet"

    @staticmethod
    def _is_fresh(df: pd.DataFrame, max_age_hours: int = 6) -> bool:
        """Check if cached data is still fresh."""
        if df.empty:
            return False
        last_date = df.index.max()
        if hasattr(last_date, 'tz_localize'):
            now = pd.Timestamp.now(tz=last_date.tz)
        else:
            now = pd.Timestamp.now()
        age = now - last_date
        return age.total_seconds() < max_age_hours * 3600


# Global instance
collector = DataCollector()

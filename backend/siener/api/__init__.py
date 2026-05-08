"""
Siener AI — FastAPI Application.

API endpoints for:
- Market analysis (single symbol)
- Global market analysis
- Cycle analysis
- Pattern analysis
- Price targets/forecasts
- Available markets
"""

from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ..config import settings
from ..data import collector
from ..engine import CycleDetector, PatternCatalog, CorrelationEngine, ConfidenceScorer
from ..orchestrator import SienerOrchestrator

# ─── App Setup ───────────────────────────────────────────────────

app = FastAPI(
    title="Siener AI",
    description="Deeper, Better Financial Market Analysis",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global orchestrator instance
siener = SienerOrchestrator()


# ─── Health ──────────────────────────────────────────────────────

@app.get("/api/siener/health")
async def health_check():
    return {
        "service": "Siener AI",
        "status": "healthy",
        "version": "0.1.0",
        "timestamp": datetime.utcnow().isoformat(),
    }


# ─── Market Analysis ─────────────────────────────────────────────

@app.get("/api/analysis/market/{symbol}")
async def analyze_market(
    symbol: str,
    period: str = Query("2y", description="Data period (1mo, 6mo, 1y, 2y, 5y, max)"),
    interval: str = Query("1d", description="Data interval (1d, 1wk, 1mo)"),
    include_correlation: bool = Query(True),
):
    """
    Full Siener AI analysis for a single symbol.

    Returns complete cycle, pattern, correlation, and confidence analysis.
    """
    try:
        result = siener.analyze(
            symbol=symbol.upper(),
            period=period,
            interval=interval,
            include_correlation=include_correlation,
        )
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/global")
async def analyze_global(
    symbols: Optional[str] = Query(None, description="Comma-separated symbols (default: SPY,QQQ,IWM,GLD,TLT,VIX)"),
):
    """
    Global market analysis across multiple key indices.

    Returns cross-market sentiment and analysis.
    """
    try:
        sym_list = [s.strip().upper() for s in symbols.split(",")] if symbols else None
        result = siener.analyze_global(symbols=sym_list)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── Cycle Analysis ──────────────────────────────────────────────

@app.get("/api/analysis/cycles/{symbol}")
async def analyze_cycles(
    symbol: str,
    period: str = Query("5y", description="Longer period for better cycle detection"),
):
    """
    Detailed cycle analysis for a symbol.

    Returns primary cycle, harmonics, turning points, and phase position.
    """
    try:
        cycles = CycleDetector()
        df = collector.fetch(symbol.upper(), period=period)

        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data for {symbol}")

        result = cycles.analyze(df, symbol.upper())

        return {"success": True, "data": result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── Pattern Analysis ────────────────────────────────────────────

@app.get("/api/analysis/patterns/{symbol}")
async def analyze_patterns(
    symbol: str,
    lookback: int = Query(60, description="Lookback period in bars"),
):
    """
    Pattern analysis: detect current formation, find historical analogs.
    """
    try:
        catalog = PatternCatalog()
        df = collector.fetch(symbol.upper(), period="1y")

        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data for {symbol}")

        result = catalog.analyze(df, symbol.upper(), lookback=lookback)
        return {"success": True, "data": result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── Forecast ────────────────────────────────────────────────────

@app.get("/api/forecast/{symbol}")
async def forecast(
    symbol: str,
    horizon: int = Query(30, description="Forecast horizon in days"),
):
    """
    Price forecast with confidence scores.

    Combines cycle analysis and pattern matching for multi-timeframe targets.
    """
    try:
        # Run analysis
        result = siener.analyze(symbol.upper(), include_correlation=False)

        # Filter targets to requested horizon
        targets = {}
        if result.price_targets:
            for label, target in result.price_targets.items():
                days = int(label.split("_")[0])
                if days <= horizon * 3:  # include up to 3x the horizon
                    targets[label] = target

        return {
            "success": True,
            "data": {
                "symbol": symbol.upper(),
                "forecast_horizon_days": horizon,
                "generated_at": result.timestamp,
                "current_price": result.current_price,
                "forecast_confidence": result.confidence["overall"],
                "price_targets": targets,
                "direction": result.confidence["direction"],
                "risk_assessment": {
                    "risk_level": result.risk_level,
                    "probability_scenarios": {
                        "bullish": round(result.confidence["overall"] * 0.7, 3) if result.confidence["direction"] == "bullish" else round((1 - result.confidence["overall"]) * 0.3, 3),
                        "neutral": 0.2,
                        "bearish": round(result.confidence["overall"] * 0.7, 3) if result.confidence["direction"] == "bearish" else round((1 - result.confidence["overall"]) * 0.3, 3),
                    },
                },
                "key_factors": result.key_insights,
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── Available Markets ───────────────────────────────────────────

@app.get("/api/markets/available")
async def available_markets():
    """Returns available market categories and sample symbols."""
    return {
        "success": True,
        "data": {
            "indices": ["SPY", "QQQ", "IWM", "DIA", "VIX"],
            "sectors": {
                "Technology": "XLK",
                "Healthcare": "XLV",
                "Financials": "XLF",
                "Energy": "XLE",
                "Consumer Discretionary": "XLY",
                "Consumer Staples": "XLP",
                "Industrials": "XLI",
                "Materials": "XLB",
                "Utilities": "XLU",
            },
            "commodities": ["GLD", "SLV", "USO", "UNG"],
            "bonds": ["TLT", "IEF", "SHY"],
            "forex": ["EURUSD=X", "GBPUSD=X", "USDJPY=X"],
            "crypto": ["BTC-USD", "ETH-USD"],
            "stocks": ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "NVDA", "META"],
        },
    }

# Siener AI — Architecture & Implementation Plan

> **For Hermes:** Use subagent-driven-development to implement phase by phase. TDD throughout.

**Goal:** Build a deeper, better Socrates AI — a SaaS financial market analysis platform using cycle-based pattern recognition and multi-domain data correlation.

**Architecture:** Hybrid system — pattern recognition engine (NOT an LLM wrapper) + cycle analysis (ECM-like) + multi-source data pipeline + autonomous agents for business ops + React dashboard + subscription SaaS.

**Tech Stack:** Python 3.11+, FastAPI, PostgreSQL, Redis, React/TypeScript, scikit-learn, pandas, numpy, scipy, plotly, yfinance + additional data APIs.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Siener AI Platform                      │
├─────────────────────────────────────────────────────────┤
│  React Dashboard  │  API Layer (FastAPI)  │  Auth/Payments │
├─────────────────────────────────────────────────────────┤
│              PATTERN RECOGNITION ENGINE                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ Cycle     │  │ Pattern  │  │ Correlation│ │ Confidence│ │
│  │ Detector  │  │ Catalog  │  │ Engine    │  │ Scorer   │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
├─────────────────────────────────────────────────────────┤
│              DATA PIPELINE                                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ Market    │  │ Geo/     │  │ Sentiment │  │ Climate/  │ │
│  │ Data      │  │ Political│  │ Analysis  │  │ Events    │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
├─────────────────────────────────────────────────────────┤
│  PostgreSQL (historical)  │  Redis (cache/realtime)       │
└─────────────────────────────────────────────────────────┘
```

## Core Principles (From Armstrong's Model)

1. **Patterns over predictions** — Catalog human behavioral patterns in market movement (100,000+ patterns)
2. **Cycles, not lines** — Everything is cyclical (ECM 3,141-day cycle, harmonics, turning points)
3. **Multi-domain data** — Markets don't exist in isolation. Correlate: weather, geopolitics, disease, social sentiment
4. **Human behavior is the constant** — Wheat patterns = stock patterns because humans react the same way to price
5. **Transparency** — Not a black box neural net. Explainable pattern matching with confidence scores

---

## Phase 1: Foundation — Project Setup & Data Pipeline (Day 1-2)

### Task 1.1: Initialize project structure
```
siener-ai/
├── backend/
│   ├── siener/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app entry
│   │   ├── config.py            # Settings from .env
│   │   ├── data/                # Data pipeline
│   │   │   ├── __init__.py
│   │   │   ├── collector.py     # Market data collection
│   │   │   ├── sources.py       # API sources (yfinance, FRED, etc.)
│   │   │   └── pipeline.py      # ETL pipeline
│   │   ├── engine/              # Pattern recognition engine
│   │   │   ├── __init__.py
│   │   │   ├── cycles.py        # Cycle detection (FFT, wavelet)
│   │   │   ├── patterns.py      # Pattern catalog & matching
│   │   │   ├── correlation.py   # Cross-domain correlation
│   │   │   └── scoring.py       # Confidence scoring
│   │   ├── models/              # Data models (SQLAlchemy)
│   │   │   ├── __init__.py
│   │   │   ├── market.py        # Market data models
│   │   │   ├── pattern.py       # Pattern catalog models
│   │   │   └── user.py          # User/subscription models
│   │   ├── api/                 # API routes
│   │   │   ├── __init__.py
│   │   │   ├── analysis.py      # Market analysis endpoints
│   │   │   ├── patterns.py      # Pattern endpoints
│   │   │   └── auth.py          # Auth endpoints
│   │   └── agents/              # Autonomous agents (Phase 4)
│   ├── tests/
│   ├── requirements.txt
│   └── alembic/                 # DB migrations
├── frontend/                    # React app (Phase 3)
├── docker-compose.yml
└── .env
```

### Task 1.2: Set up Docker environment
- PostgreSQL 16 (historical data: centuries of market data)
- Redis 7 (cache, real-time processing)
- Python 3.11 with FastAPI
- docker-compose.yml with all services

### Task 1.3: Build data collector
- Yahoo Finance (stocks, ETFs, forex)
- FRED API (economic indicators: interest rates, GDP, employment)
- CoinGecko/alternative (crypto data)
- Weather/climate data (NOAA or Open-Meteo)
- News/sentiment APIs (Tavily, Firecrawl for scraping)

### Task 1.4: Build ETL pipeline
- Ingest raw data → normalize → store in PostgreSQL
- Daily scheduled collection via cron/background tasks
- Historical backfill (go as far back as available — decades minimum)

---

## Phase 2: Pattern Recognition Engine (Day 3-5)

### Task 2.1: Cycle Detector
- FFT (Fast Fourier Transform) for dominant frequency detection
- Wavelet analysis for time-varying cycles
- ECM-like 3,141-day primary cycle detection
- Harmonic analysis (secondary, tertiary cycles)
- Turning point identification (cycle inflection points)

### Task 2.2: Pattern Catalog
- Segment price history into patterns (M-shape, W-shape, cup-handle, etc.)
- Store patterns with metadata: duration, amplitude, volume profile
- Pattern matching: given current price action, find historical analogs
- Pattern similarity scoring (DTW — Dynamic Time Warping)

### Task 2.3: Correlation Engine
- Cross-asset correlation matrix (real-time updating)
- Leading/lagging indicator analysis
- Sector rotation detection
- Capital flow analysis (where money is moving)

### Task 2.4: Confidence Scorer
- Multi-factor scoring: cycle alignment + pattern match + correlation + sentiment
- Weighted ensemble (not black box — transparent weights)
- Historical backtesting framework
- Accuracy tracking per signal type

---

## Phase 3: API & Dashboard (Day 6-8)

### Task 3.1: FastAPI Backend
- `/api/analysis/market/{symbol}` — Full market analysis
- `/api/analysis/cycles/{symbol}` — Cycle detection results
- `/api/analysis/patterns/{symbol}` — Pattern matches
- `/api/analysis/global` — Cross-market analysis
- `/api/forecast/{symbol}?horizon=30` — Price targets with confidence
- `/api/data/sources` — Available data sources

### Task 3.2: React Dashboard
- Reuse existing React components from Manus project (Dashboard, Watchlist, etc.)
- Real-time market analysis view
- Cycle visualization (sine wave overlays)
- Pattern match display (chart overlays)
- Confidence score dashboard
- User watchlists

### Task 3.3: Auth & Subscription
- JWT authentication
- Stripe subscription tiers: Basic ($29/mo), Pro ($79/mo), Enterprise ($199/mo)
- Yoco for South African payments
- User management

---

## Phase 4: Autonomous Agents (Day 9-10)

### Task 4.1: Market Analysis Agent
- Daily market scan across watchlist symbols
- Generate morning brief with cycle positions
- Alert on turning points and pattern matches

### Task 4.2: Marketing Agent
- Auto-generate market insight content for social
- Schedule posts via Buffer API
- Track engagement metrics

### Task 4.3: Operations Agent
- System health monitoring
- Data pipeline health checks
- Revenue dashboard and reporting

---

## Phase 5: Launch & Deploy (Day 11-12)

### Task 5.1: Production Deployment
- Hetzner CPX21 (2 vCPU, 4GB RAM) at ~€4.15/month
- Docker Compose in production
- Nginx reverse proxy + SSL (Let's Encrypt)
- PM2 or systemd for process management

### Task 5.2: Launch Checklist
- Domain: sienerai.com (or similar)
- Stripe/Yoco live keys
- Buffer social accounts
- Initial market analysis content
- Landing page

---

## Key Differences From Manus-Generated Siener

| Manus Version | Our Version |
|---|---|
| OpenAI API wrapper pretending to analyze | Real cycle detection + pattern matching |
| Mock data everywhere | Real data pipeline (yfinance, FRED, etc.) |
| Agents with no actual logic | Agents that run real analysis |
| Flat file dump, no structure | Proper Python package with tests |
| "41 specialists" marketing fluff | 3-4 real agents doing actual work |
| No testing | TDD throughout |

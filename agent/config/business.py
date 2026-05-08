"""
Siener AI Agent — Business Config.
Domain: sienerai.com | DeepSeek: sk-f6fab3... ($15)
"""

SIENER_CONFIG = {
    "company": "Siener AI",
    "domain": "sienerai.com",
    "google_account": "dailyingsighttoday@gmail.com",
    "product": {
        "type": "Financial Market Analysis SaaS",
        "tiers": [
            {"name": "Daily Report", "price_usd": 7},
            {"name": "Pro Platform", "price_usd": 29},
            {"name": "Enterprise API", "price_usd": 199},
        ],
        "symbols": ["GLD", "SPY", "BTC-USD", "QQQ", "IWM"],
        "accuracy": "70-75% directional, 3.12 profit factor on gold",
    },
    "engine": {
        "location": "~/Manus-Projects-WORKING/_consolidated/siener-ai/backend/",
        "api_port": 8000,
    },
    "payment": {
        "provider": "paystack",
        "note": "Migrate dailyinsighttoday.com Paystack credentials",
    },
    "socials": {
        "twitter": "@SienerAI",
        "linkedin": "Siener AI Business Page",
        "telegram": "Siener AI Daily",
    },
    "status": "ENGINE_BUILT — Needs deployment to sienerai.com",
}

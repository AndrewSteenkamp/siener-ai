"""
Siener AI — Main entry point.

Run with:
    cd backend && python -m siener.main
Or:
    uvicorn siener.main:app --reload
"""

from .api import app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

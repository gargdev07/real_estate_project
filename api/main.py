import sys, os
import logging

# ── Ensure sibling modules are importable (required for Vercel serverless) ────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles


from database import check_db_connection
from config import settings
from routers import auth_router, listings, agents, transactions, analytics

# ── CREATE APP ─────────────────────────────────────────────
app = FastAPI(
    title="Real Estate Listing & Market Analysis API",
    description="""
## Real Estate Listing & Market Analysis System

A complete backend for managing Indian real estate listings, agents, buyers, and transactions
across Gurgaon, Hyderabad, Kolkata, and Mumbai.

### Features
- 🏠 Full CRUD for **Listings**, **Agents**, and **Transactions**
- 📊 5 analytical endpoints powering the dashboard visualizations
- 🔐 JWT-based authentication (Bearer token)
- PostgreSQL materialized views for selected dashboard aggregations
- 📈 Price trends, locality demand heatmap, property distribution, agent leaderboard

### Quick Start
Configure local credentials with the root `.env` file, initialize the database, then authenticate at `/auth/login`. The seed scripts read `ADMIN_PASSWORD` and `ANALYST_PASSWORD` from the environment. Never use sample credentials in a deployed environment.

    """,
    version="1.0.0",
    contact={"name": "Real Estate Analytics Team"},
    license_info={"name": "MIT"},
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.getLogger(__name__).error("Unhandled API error", exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth_router.router)
app.include_router(listings.router)
app.include_router(agents.router)
app.include_router(transactions.router)
app.include_router(analytics.router)

# ── Static files (serve frontend) ────────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(FRONTEND_DIR):
    app.mount("/app", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
    for directory in ("js", "css"):
        app.mount(f"/{directory}", StaticFiles(directory=os.path.join(FRONTEND_DIR, directory)), name=directory)


# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"], summary="API health check")
def health():
    db_ok = check_db_connection()
    return {
        "status": "healthy" if db_ok else "degraded",
        "database": "connected" if db_ok else "unreachable",
        "version": "1.0.0",
    }


@app.get("/", tags=["Health"], include_in_schema=False)
def root():
    return {
        "message": "Real Estate API is running",
        "docs": "/docs",
        "health": "/health",
        "frontend": "/app",
    }

from fastapi import APIRouter

from app.api.v1.routers import (
    activity,
    backtests,
    config,
    health,
    paper_trading,
    scoring,
    signals,
    wallets,
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["health"])
api_router.include_router(config.router, tags=["config"])
api_router.include_router(wallets.router, tags=["wallets"])
api_router.include_router(scoring.router, tags=["scoring"])
api_router.include_router(signals.router, tags=["signals"])
api_router.include_router(backtests.router, tags=["backtests"])
api_router.include_router(paper_trading.router, tags=["paper-trading"])
api_router.include_router(activity.router, tags=["activity"])

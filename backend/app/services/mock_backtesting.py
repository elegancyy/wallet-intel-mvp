"""MOCK: Backtest runner for MVP. Replace with real market data backtesting later."""

from datetime import datetime, timezone
from typing import Any, Dict

from sqlalchemy.orm import Session

from app.models.backtest import BacktestRun
from app.schemas.backtest import BacktestCreate

MOCK_BACKTEST_NOTE = "Mock backtest metrics for MVP only."


def _mock_metrics(strategy_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "strategy": strategy_name,
        "trades": 12,
        "win_rate": 0.58,
        "max_drawdown": -0.12,
        "net_return": 0.22,
        "notes": MOCK_BACKTEST_NOTE,
        "params": params,
    }


def create_mock_backtest(db: Session, payload: BacktestCreate) -> BacktestRun:
    metrics = _mock_metrics(payload.strategy_name, payload.params)
    run = BacktestRun(
        strategy_name=payload.strategy_name,
        params=payload.params,
        metrics=metrics,
        finished_at=datetime.now(timezone.utc),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return run

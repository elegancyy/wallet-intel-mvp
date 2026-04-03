from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.backtest import BacktestRun
from app.schemas.backtest import BacktestCreate, BacktestRead
from app.services.mock_backtesting import create_mock_backtest

router = APIRouter()


@router.post("/backtests", response_model=BacktestRead)
def create_backtest(payload: BacktestCreate, db: Session = Depends(get_db)) -> BacktestRun:
    return create_mock_backtest(db, payload)


@router.get("/backtests", response_model=list[BacktestRead])
def list_backtests(db: Session = Depends(get_db)) -> list[BacktestRun]:
    return db.query(BacktestRun).order_by(BacktestRun.id.desc()).all()

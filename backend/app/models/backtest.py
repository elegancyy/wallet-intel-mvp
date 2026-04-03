from sqlalchemy import Column, DateTime, Integer, String, func
from sqlalchemy.types import JSON

from app.db.base import Base


class BacktestRun(Base):
    __tablename__ = "backtest_runs"

    id = Column(Integer, primary_key=True, index=True)
    strategy_name = Column(String, nullable=False)
    params = Column(JSON, nullable=False, default=dict)
    metrics = Column(JSON, nullable=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    finished_at = Column(DateTime(timezone=True), nullable=True)

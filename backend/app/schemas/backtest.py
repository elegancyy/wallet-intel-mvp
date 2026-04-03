from datetime import datetime
from typing import Any, Dict

from pydantic import BaseModel, ConfigDict, Field


class BacktestCreate(BaseModel):
    strategy_name: str
    params: Dict[str, Any] = Field(default_factory=dict)


class BacktestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    strategy_name: str
    params: Dict[str, Any]
    metrics: Dict[str, Any] | None = None
    started_at: datetime
    finished_at: datetime | None = None

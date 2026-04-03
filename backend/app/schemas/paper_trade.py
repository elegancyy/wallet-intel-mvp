from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, Field


class PaperTradeCreate(BaseModel):
    strategy_name: str
    side: str
    quantity: float
    price: Optional[float] = None
    extra: Dict[str, Any] = Field(default_factory=dict)


class PaperTradeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    strategy_name: str
    side: str
    quantity: float
    price: Optional[float] = None
    status: str
    extra: Dict[str, Any] | None = None
    created_at: datetime

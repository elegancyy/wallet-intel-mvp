from datetime import datetime

from typing import Optional

from pydantic import BaseModel, ConfigDict


class SignalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    wallet_id: int
    wallet_address: Optional[str] = None
    signal_type: str
    score: float
    confidence: float
    explanation: Optional[str] = None
    created_at: datetime

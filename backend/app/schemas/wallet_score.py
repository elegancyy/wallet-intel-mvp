from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class WalletScoreRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    wallet_id: int
    score: float
    explanation: Optional[str] = None
    created_at: datetime

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict


class WalletActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    wallet_id: int
    chain: str
    tx_hash: str
    event_type: str
    direction: str
    asset: Optional[str] = None
    amount: Optional[float] = None
    counterparty: Optional[str] = None
    block_number: Optional[int] = None
    occurred_at: Optional[datetime] = None
    raw: Dict[str, Any]
    created_at: datetime

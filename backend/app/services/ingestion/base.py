from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional, Protocol


@dataclass
class NormalizedWalletEvent:
    chain: str
    wallet_address: str
    tx_hash: str
    event_type: str
    direction: str
    asset: Optional[str]
    amount: Optional[float]
    counterparty: Optional[str]
    block_number: Optional[int]
    occurred_at: Optional[datetime]
    raw: Dict[str, Any]


class WalletActivityProvider(Protocol):
    chain: str

    def fetch_recent_activity(self, address: str, limit: int = 25) -> list[NormalizedWalletEvent]:
        ...

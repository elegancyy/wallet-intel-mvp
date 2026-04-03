from datetime import datetime, timedelta, timezone
from typing import Dict

from app.db.session import SessionLocal
from app.models.wallet_activity import WalletActivity


def _wallet_payload(address: str, chain: str = "ethereum") -> Dict[str, str]:
    return {"chain": chain, "address": address, "label": "Scoring Wallet"}


def test_event_aware_scoring(client) -> None:
    payload = _wallet_payload("0x000000000000000000000000000000000000abcd")
    wallet_resp = client.post("/api/v1/wallets", json=payload)
    wallet_id = wallet_resp.json()["id"]

    now = datetime.now(timezone.utc)
    events = [
        WalletActivity(
            wallet_id=wallet_id,
            chain="ethereum",
            tx_hash="0x1",
            event_type="external",
            direction="in",
            asset="ETH",
            amount=1.5,
            counterparty="0x111",
            block_number=100,
            occurred_at=now - timedelta(days=1),
            raw={"mock": 1},
        ),
        WalletActivity(
            wallet_id=wallet_id,
            chain="ethereum",
            tx_hash="0x2",
            event_type="erc20",
            direction="out",
            asset="USDC",
            amount=20,
            counterparty="0x222",
            block_number=101,
            occurred_at=now - timedelta(days=3),
            raw={"mock": 2},
        ),
        WalletActivity(
            wallet_id=wallet_id,
            chain="ethereum",
            tx_hash="0x3",
            event_type="erc20",
            direction="in",
            asset="USDC",
            amount=5,
            counterparty="0x333",
            block_number=102,
            occurred_at=now - timedelta(days=5),
            raw={"mock": 3},
        ),
    ]

    with SessionLocal() as session:
        session.add_all(events)
        session.commit()

    score_resp = client.get(f"/api/v1/wallets/{wallet_id}/score")
    assert score_resp.status_code == 200
    data = score_resp.json()
    assert data["score"] > 0
    expected = (
        "tx_count=3; recency_days=1; active_days_30d=3; "
        "asset_diversity=2; inbound=2; outbound=1"
    )
    assert data["explanation"] == expected

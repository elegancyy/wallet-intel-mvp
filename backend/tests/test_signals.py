from datetime import datetime, timedelta, timezone

from app.db.session import SessionLocal
from app.models.wallet_activity import WalletActivity


def _create_wallet(client, address: str) -> int:
    payload = {"chain": "ethereum", "address": address, "label": "Signal Wallet"}
    response = client.post("/api/v1/wallets", json=payload)
    return response.json()["id"]


def _insert_events(wallet_id: int, events: list[WalletActivity]) -> None:
    with SessionLocal() as session:
        session.add_all(events)
        session.commit()


def test_signal_buy_based_on_activity(client) -> None:
    wallet_id = _create_wallet(client, "0x000000000000000000000000000000000000babe")
    now = datetime.now(timezone.utc)
    events = []
    for i in range(10):
        events.append(
            WalletActivity(
                wallet_id=wallet_id,
                chain="ethereum",
                tx_hash=f"0xbuy{i}",
                event_type="erc20",
                direction="in" if i % 2 == 0 else "out",
                asset="USDC" if i % 3 == 0 else "ETH",
                amount=1.0 + i,
                counterparty=f"0x{i:02x}",
                block_number=100 + i,
                occurred_at=now - timedelta(days=i),
                raw={"mock": i},
            )
        )
    _insert_events(wallet_id, events)

    response = client.get(f"/api/v1/wallets/{wallet_id}/signals")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    signal = data[0]
    assert signal["signal_type"] == "buy"
    assert signal["confidence"] >= 0.4
    assert "score=" in signal["explanation"]


def test_signal_sell_based_on_activity(client) -> None:
    wallet_id = _create_wallet(client, "0x000000000000000000000000000000000000d00d")
    now = datetime.now(timezone.utc)
    events = [
        WalletActivity(
            wallet_id=wallet_id,
            chain="ethereum",
            tx_hash="0xsell1",
            event_type="external",
            direction="out",
            asset="ETH",
            amount=0.5,
            counterparty="0xaaa",
            block_number=200,
            occurred_at=now - timedelta(days=2),
            raw={"mock": "sell1"},
        ),
        WalletActivity(
            wallet_id=wallet_id,
            chain="ethereum",
            tx_hash="0xsell2",
            event_type="external",
            direction="out",
            asset="ETH",
            amount=1.0,
            counterparty="0xbbb",
            block_number=201,
            occurred_at=now - timedelta(days=3),
            raw={"mock": "sell2"},
        ),
    ]
    _insert_events(wallet_id, events)

    response = client.get(f"/api/v1/wallets/{wallet_id}/signals")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    signal = data[0]
    assert signal["signal_type"] == "sell"
    assert "score=" in signal["explanation"]

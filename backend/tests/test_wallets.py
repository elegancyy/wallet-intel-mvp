from typing import Dict


def _wallet_payload(address: str, chain: str = "ethereum") -> Dict[str, str]:
    return {"chain": chain, "address": address, "label": "Test Wallet"}


def test_wallet_creation(client) -> None:
    payload = _wallet_payload("0x000000000000000000000000000000000000dead")
    response = client.post("/api/v1/wallets", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["chain"] == "ethereum"
    assert data["address"] == payload["address"]
    assert data["label"] == "Test Wallet"
    assert "id" in data


def test_duplicate_wallet_rejection(client) -> None:
    payload = _wallet_payload("0x000000000000000000000000000000000000bEEF")
    first = client.post("/api/v1/wallets", json=payload)
    assert first.status_code == 200

    second = client.post("/api/v1/wallets", json=payload)
    assert second.status_code == 409
    data = second.json()
    assert data["error"]["code"] == "wallet_exists"


def test_mock_score_creation(client) -> None:
    payload = _wallet_payload("0x000000000000000000000000000000000000c0fe")
    wallet_resp = client.post("/api/v1/wallets", json=payload)
    wallet_id = wallet_resp.json()["id"]

    score_resp = client.get(f"/api/v1/wallets/{wallet_id}/score")
    assert score_resp.status_code == 200
    data = score_resp.json()
    assert data["wallet_id"] == wallet_id
    assert isinstance(data["score"], float)
    assert data["explanation"]


def test_mock_signal_generation(client) -> None:
    payload = _wallet_payload("0x000000000000000000000000000000000000f00d")
    wallet_resp = client.post("/api/v1/wallets", json=payload)
    wallet_id = wallet_resp.json()["id"]

    signals_resp = client.get(f"/api/v1/wallets/{wallet_id}/signals")
    assert signals_resp.status_code == 200
    signals = signals_resp.json()
    assert len(signals) == 1
    assert signals[0]["wallet_id"] == wallet_id
    assert signals[0]["signal_type"] in {"buy", "sell", "hold", "watch"}
    assert signals[0]["confidence"] >= 0
    assert signals[0]["explanation"]

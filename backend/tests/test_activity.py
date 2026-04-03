
def test_activity_list_empty(client) -> None:
    payload = {"chain": "ethereum", "address": "0x000000000000000000000000000000000000bead", "label": "Activity"}
    wallet_resp = client.post("/api/v1/wallets", json=payload)
    wallet_id = wallet_resp.json()["id"]

    response = client.get(f"/api/v1/wallets/{wallet_id}/activity")
    assert response.status_code == 200
    assert response.json() == []


def test_config_endpoint(client) -> None:
    response = client.get("/api/v1/config")
    assert response.status_code == 200
    data = response.json()
    assert "allowed_chains" in data
    assert "providers" in data
    assert "ethereum_ingestion_configured" in data
    assert "app_flags" in data
    assert "ethereum" in data["allowed_chains"]
    assert "ethereum" in data["providers"]
    assert data["ethereum_ingestion_configured"] is True
    assert data["providers"]["ethereum"] == ["alchemy"]

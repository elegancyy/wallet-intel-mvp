from typing import Any, Dict

from app.services.ingestion.ethereum_alchemy import normalize_alchemy_transfer


def test_normalize_alchemy_transfer_inbound() -> None:
    wallet = "0x000000000000000000000000000000000000beef"
    transfer: Dict[str, Any] = {
        "hash": "0xabc",
        "blockNum": "0x10",
        "from": "0x000000000000000000000000000000000000c0fe",
        "to": wallet,
        "value": "1.25",
        "asset": "ETH",
        "category": "external",
        "metadata": {"blockTimestamp": "2024-01-01T00:00:00Z"},
    }

    event = normalize_alchemy_transfer(transfer, wallet)

    assert event.chain == "ethereum"
    assert event.tx_hash == "0xabc"
    assert event.direction == "in"
    assert event.asset == "ETH"
    assert event.amount == 1.25
    assert event.block_number == 16
    assert event.counterparty == "0x000000000000000000000000000000000000c0fe"


def test_normalize_alchemy_transfer_outbound() -> None:
    wallet = "0x000000000000000000000000000000000000beef"
    transfer: Dict[str, Any] = {
        "hash": "0xdef",
        "blockNum": "0x20",
        "from": wallet,
        "to": "0x000000000000000000000000000000000000feed",
        "value": 2,
        "asset": "USDC",
        "category": "erc20",
        "metadata": {"blockTimestamp": "2024-02-01T12:00:00Z"},
    }

    event = normalize_alchemy_transfer(transfer, wallet)

    assert event.chain == "ethereum"
    assert event.direction == "out"
    assert event.counterparty == "0x000000000000000000000000000000000000feed"
    assert event.amount == 2.0
    assert event.block_number == 32

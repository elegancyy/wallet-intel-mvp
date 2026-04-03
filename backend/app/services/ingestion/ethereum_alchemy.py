from datetime import datetime
from typing import Any, Dict, Optional

import httpx

from app.core.config import settings
from app.core.errors import APIError
from app.services.ingestion.base import NormalizedWalletEvent, WalletActivityProvider


class AlchemyEthereumActivityProvider:
    chain = "ethereum"

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None) -> None:
        self.api_key = api_key or settings.ALCHEMY_API_KEY
        self.base_url = base_url or settings.ALCHEMY_BASE_URL
        if not self.api_key:
            raise APIError(
                status_code=400,
                code="missing_api_key",
                message="Alchemy API key is required for Ethereum ingestion",
            )
        if not self.base_url:
            raise APIError(
                status_code=400,
                code="missing_provider_url",
                message="Alchemy base URL is required for Ethereum ingestion",
            )
        self.url = f"{self.base_url.rstrip('/')}/{self.api_key}"

    def fetch_recent_activity(self, address: str, limit: int = 25) -> list[NormalizedWalletEvent]:
        transfers: list[dict] = []
        transfers.extend(
            self._fetch_transfers({"fromAddress": address}, limit)
        )
        transfers.extend(
            self._fetch_transfers({"toAddress": address}, limit)
        )
        normalized = normalize_alchemy_transfers(transfers, address)
        normalized.sort(key=lambda event: event.block_number or 0, reverse=True)
        return normalized[:limit]

    def _fetch_transfers(self, address_filter: Dict[str, Any], limit: int) -> list[Dict[str, Any]]:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "alchemy_getAssetTransfers",
            "params": [
                {
                    "fromBlock": "0x0",
                    "toBlock": "latest",
                    "maxCount": hex(limit),
                    "category": ["external", "internal", "erc20", "erc721", "erc1155"],
                    "withMetadata": True,
                    "excludeZeroValue": True,
                    "order": "desc",
                    **address_filter,
                }
            ],
        }
        try:
            response = httpx.post(self.url, json=payload, timeout=20)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise APIError(
                status_code=502,
                code="provider_error",
                message="Failed to fetch Ethereum activity from provider",
                details={"error": str(exc)},
            ) from exc

        data = response.json()
        if "error" in data:
            raise APIError(
                status_code=502,
                code="provider_error",
                message="Provider returned an error",
                details=data.get("error"),
            )
        result = data.get("result", {})
        transfers = result.get("transfers", [])
        if not isinstance(transfers, list):
            return []
        return transfers


def normalize_alchemy_transfers(
    transfers: list[Dict[str, Any]],
    wallet_address: str,
) -> list[NormalizedWalletEvent]:
    normalized: list[NormalizedWalletEvent] = []
    for transfer in transfers:
        normalized.append(normalize_alchemy_transfer(transfer, wallet_address))
    return normalized


def normalize_alchemy_transfer(
    transfer: Dict[str, Any],
    wallet_address: str,
) -> NormalizedWalletEvent:
    wallet = wallet_address.lower()
    from_addr = str(transfer.get("from") or "").lower()
    to_addr = str(transfer.get("to") or "").lower()

    if from_addr == wallet and to_addr == wallet:
        direction = "self"
    elif to_addr == wallet:
        direction = "in"
    elif from_addr == wallet:
        direction = "out"
    else:
        direction = "unknown"

    tx_hash = transfer.get("hash") or transfer.get("txHash") or ""
    event_type = transfer.get("category") or "transfer"
    asset = transfer.get("asset")
    amount = _parse_float(transfer.get("value"))
    counterparty = to_addr if direction == "out" else from_addr
    block_number = _parse_block_number(transfer.get("blockNum"))
    occurred_at = _parse_timestamp(
        (transfer.get("metadata") or {}).get("blockTimestamp")
    )

    return NormalizedWalletEvent(
        chain="ethereum",
        wallet_address=wallet,
        tx_hash=str(tx_hash),
        event_type=str(event_type),
        direction=direction,
        asset=str(asset) if asset is not None else None,
        amount=amount,
        counterparty=counterparty or None,
        block_number=block_number,
        occurred_at=occurred_at,
        raw=transfer,
    )


def _parse_block_number(value: Any) -> Optional[int]:
    if value is None:
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            if value.startswith("0x"):
                return int(value, 16)
            return int(value)
        except ValueError:
            return None
    return None


def _parse_timestamp(value: Any) -> Optional[datetime]:
    if not value or not isinstance(value, str):
        return None
    try:
        cleaned = value.replace("Z", "+00:00")
        return datetime.fromisoformat(cleaned)
    except ValueError:
        return None


def _parse_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

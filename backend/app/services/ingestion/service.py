from sqlalchemy.orm import Session

from app.core.errors import APIError
from app.models.wallet import Wallet
from app.models.wallet_activity import WalletActivity
from app.services.ingestion.base import NormalizedWalletEvent, WalletActivityProvider
from app.services.ingestion.ethereum_alchemy import AlchemyEthereumActivityProvider


def get_provider(chain: str) -> WalletActivityProvider:
    if chain == "ethereum":
        return AlchemyEthereumActivityProvider()
    raise APIError(
        status_code=400,
        code="unsupported_chain",
        message="No ingestion provider available for this chain",
        details={"chain": chain},
    )


def ingest_wallet_activity(
    db: Session,
    wallet: Wallet,
    limit: int = 25,
) -> list[WalletActivity]:
    provider = get_provider(wallet.chain)
    normalized = provider.fetch_recent_activity(wallet.address, limit=limit)

    if not normalized:
        return []

    tx_hashes = {event.tx_hash for event in normalized if event.tx_hash}
    existing_hashes = set()
    if tx_hashes:
        rows = (
            db.query(WalletActivity.tx_hash)
            .filter(WalletActivity.wallet_id == wallet.id)
            .filter(WalletActivity.tx_hash.in_(tx_hashes))
            .all()
        )
        existing_hashes = {row[0] for row in rows}

    stored: list[WalletActivity] = []
    seen_hashes: set[str] = set()
    for event in normalized:
        if not event.tx_hash or event.tx_hash in existing_hashes:
            continue
        if event.tx_hash in seen_hashes:
            continue
        seen_hashes.add(event.tx_hash)
        stored.append(_persist_event(db, wallet, event))

    db.commit()
    for item in stored:
        db.refresh(item)
    return stored


def _persist_event(
    db: Session,
    wallet: Wallet,
    event: NormalizedWalletEvent,
) -> WalletActivity:
    activity = WalletActivity(
        wallet_id=wallet.id,
        chain=event.chain,
        tx_hash=event.tx_hash,
        event_type=event.event_type,
        direction=event.direction,
        asset=event.asset,
        amount=event.amount,
        counterparty=event.counterparty,
        block_number=event.block_number,
        occurred_at=event.occurred_at,
        raw=event.raw,
    )
    db.add(activity)
    return activity

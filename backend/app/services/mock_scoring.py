from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.wallet import Wallet
from app.models.wallet_activity import WalletActivity
from app.models.wallet_score import WalletScore


def compute_mock_score(events: list[WalletActivity] | None) -> tuple[float, str]:
    """
    Deterministic event-aware scoring heuristic (MVP).

    Features used:
    - unique transaction count
    - active days (last 30d)
    - asset diversity
    - recency
    - inbound vs outbound flow balance
    """

    events = events or []
    unique_tx = {e.tx_hash for e in events if getattr(e, "tx_hash", None)}
    tx_count = len(unique_tx)

    now = datetime.now(timezone.utc)

    timestamps = []
    for e in events:
        ts = getattr(e, "occurred_at", None)
        if ts:
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            timestamps.append(ts)

    most_recent = max(timestamps) if timestamps else None
    recency_days = max(0, (now - most_recent).days) if most_recent else None

    active_days_30d = {
        ts.date()
        for ts in timestamps
        if (now - ts).days <= 30
    }

    assets = {e.asset for e in events if getattr(e, "asset", None)}

    inbound = sum(1 for e in events if getattr(e, "direction", None) == "in")
    outbound = sum(1 for e in events if getattr(e, "direction", None) == "out")

    tx_score = min(tx_count, 20) * 1.75
    if recency_days is None:
        recency_score = 0.0
    elif recency_days <= 1:
        recency_score = 20.0
    elif recency_days <= 7:
        recency_score = 12.0
    elif recency_days <= 30:
        recency_score = 6.0
    else:
        recency_score = 0.0

    if len(active_days_30d) >= 10:
        consistency_score = 15.0
    elif len(active_days_30d) >= 5:
        consistency_score = 10.0
    elif len(active_days_30d) >= 2:
        consistency_score = 5.0
    else:
        consistency_score = 0.0

    diversity_score = min(len(assets), 5) * 4.0

    if inbound > 0 and outbound > 0:
        flow_score = 10.0
    elif tx_count >= 3:
        flow_score = 5.0
    else:
        flow_score = 0.0

    score = (
        tx_score
        + recency_score
        + consistency_score
        + diversity_score
        + flow_score
    )

    score = round(max(0.0, min(score, 100.0)), 2)

    recency_value = str(recency_days) if recency_days is not None else "unknown"
    explanation = (
        f"tx_count={tx_count}; recency_days={recency_value}; "
        f"active_days_30d={len(active_days_30d)}; asset_diversity={len(assets)}; "
        f"inbound={inbound}; outbound={outbound}"
    )

    return score, explanation


def create_mock_score(
    db: Session,
    wallet: Wallet,
    events: list[WalletActivity] | None = None,
) -> WalletScore:

    score, explanation = compute_mock_score(events)

    record = WalletScore(
        wallet_id=wallet.id,
        score=score,
        explanation=explanation,
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.signal import Signal
from app.models.wallet import Wallet
from app.models.wallet_activity import WalletActivity
from app.services.mock_scoring import compute_mock_score


def _activity_metrics(events: list[WalletActivity]) -> dict:
    now = datetime.now(timezone.utc)
    timestamps = []
    for e in events:
        ts = getattr(e, "occurred_at", None)
        if not ts:
            continue
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        timestamps.append(ts)
    most_recent = max(timestamps) if timestamps else None
    recency_days = max(0, (now - most_recent).days) if most_recent else None

    assets = {e.asset for e in events if getattr(e, "asset", None)}
    inbound = sum(1 for e in events if getattr(e, "direction", None) == "in")
    outbound = sum(1 for e in events if getattr(e, "direction", None) == "out")

    return {
        "total_events": len(events),
        "recency_days": recency_days,
        "asset_diversity": len(assets),
        "inbound": inbound,
        "outbound": outbound,
    }


def _build_signal(score: float, metrics: dict) -> tuple[str, float, str]:
    total_events = metrics["total_events"]
    recency_days = metrics["recency_days"]
    asset_diversity = metrics["asset_diversity"]
    inbound = metrics["inbound"]
    outbound = metrics["outbound"]

    if total_events == 0:
        return "watch", 0.1, "score=0; reason=no activity"

    if score >= 70 and recency_days is not None and recency_days <= 7 and inbound >= outbound:
        signal_type = "buy"
    elif score <= 30 and recency_days is not None and recency_days <= 14 and outbound > inbound:
        signal_type = "sell"
    elif recency_days is not None and recency_days <= 7:
        signal_type = "hold"
    else:
        signal_type = "watch"

    confidence = 0.4
    if recency_days is not None and recency_days <= 1:
        confidence += 0.2
    elif recency_days is not None and recency_days <= 7:
        confidence += 0.1
    elif recency_days is not None and recency_days <= 30:
        confidence += 0.05
    else:
        confidence -= 0.1

    if total_events >= 10:
        confidence += 0.15
    elif total_events >= 5:
        confidence += 0.1
    else:
        confidence += 0.05

    if asset_diversity >= 3:
        confidence += 0.1
    elif asset_diversity >= 2:
        confidence += 0.05

    if inbound >= outbound + 2:
        confidence += 0.05
    elif outbound >= inbound + 2:
        confidence -= 0.05

    confidence = max(0.1, min(0.9, round(confidence, 2)))

    recency_value = recency_days if recency_days is not None else "unknown"
    explanation = (
        f"score={score:.1f}; events={total_events}; recency_days={recency_value}; "
        f"assets={asset_diversity}; inbound={inbound}; outbound={outbound}; "
        f"signal={signal_type}"
    )

    return signal_type, confidence, explanation


def create_mock_signals(
    db: Session,
    wallet: Wallet,
    events: list[WalletActivity] | None = None,
) -> Signal:
    """
    Deterministic signal generator using scoring + activity heuristics.
    Always returns exactly one signal (MVP behavior).
    """

    events = events or []
    score, _ = compute_mock_score(events)
    metrics = _activity_metrics(events)
    signal_type, confidence, explanation = _build_signal(score, metrics)

    signal = Signal(
        wallet_id=wallet.id,
        wallet=wallet,
        signal_type=signal_type,
        confidence=confidence,
        explanation=explanation,
        score=score,
    )

    db.add(signal)
    db.commit()
    db.refresh(signal)

    return signal

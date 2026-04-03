"""MOCK: Paper trading for MVP. Replace with real execution simulator later."""

from sqlalchemy.orm import Session

from app.models.paper_trade import PaperTrade
from app.schemas.paper_trade import PaperTradeCreate

MOCK_PAPER_TRADE_NOTE = "Mock paper trade fill for MVP only."


def _simulate_fill(payload: PaperTradeCreate) -> dict:
    price = payload.price if payload.price is not None else 0.0
    return {"status": "filled", "price": price, "note": MOCK_PAPER_TRADE_NOTE}


def create_mock_paper_trade(db: Session, payload: PaperTradeCreate) -> PaperTrade:
    simulation = _simulate_fill(payload)
    trade = PaperTrade(
        strategy_name=payload.strategy_name,
        side=payload.side,
        quantity=payload.quantity,
        price=simulation.get("price"),
        status=simulation.get("status", "filled"),
        extra={**payload.extra, "note": simulation.get("note")},
    )
    db.add(trade)
    db.commit()
    db.refresh(trade)
    return trade

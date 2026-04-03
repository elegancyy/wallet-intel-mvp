from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.paper_trade import PaperTrade
from app.schemas.paper_trade import PaperTradeCreate, PaperTradeRead
from app.services.mock_paper_trading import create_mock_paper_trade

router = APIRouter()


@router.post("/paper-trades", response_model=PaperTradeRead)
def create_paper_trade(payload: PaperTradeCreate, db: Session = Depends(get_db)) -> PaperTrade:
    return create_mock_paper_trade(db, payload)


@router.get("/paper-trades", response_model=list[PaperTradeRead])
def list_paper_trades(db: Session = Depends(get_db)) -> list[PaperTrade]:
    return db.query(PaperTrade).order_by(PaperTrade.id.desc()).all()

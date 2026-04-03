from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.wallet_activity import WalletActivity
from app.schemas.wallet_score import WalletScoreRead
from app.services.mock_scoring import create_mock_score
from app.services.wallets import get_wallet_or_error

router = APIRouter()


@router.get("/wallets/{wallet_id}/score", response_model=WalletScoreRead)
def score_wallet(wallet_id: int, db: Session = Depends(get_db)) -> WalletScoreRead:
    wallet = get_wallet_or_error(db, wallet_id)
    events = (
        db.query(WalletActivity)
        .filter(WalletActivity.wallet_id == wallet.id)
        .order_by(WalletActivity.id.desc())
        .limit(100)
        .all()
    )
    return create_mock_score(db, wallet, events=events)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.wallet import Wallet
from app.models.wallet_activity import WalletActivity
from app.schemas.signal import SignalRead
from app.services.mock_signals import create_mock_signals

router = APIRouter()


@router.get("/wallets/{wallet_id}/signals", response_model=list[SignalRead])
def signals_for_wallet(wallet_id: int, db: Session = Depends(get_db)):
    wallet = db.query(Wallet).filter(Wallet.id == wallet_id).first()

    if wallet is None:
        return []

    events = (
        db.query(WalletActivity)
        .filter(WalletActivity.wallet_id == wallet_id)
        .all()
    )

    signal = create_mock_signals(db, wallet, events)

    return [signal]

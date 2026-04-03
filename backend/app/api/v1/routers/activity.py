from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.wallet_activity import WalletActivity
from app.schemas.wallet_activity import WalletActivityRead
from app.services.ingestion.service import ingest_wallet_activity
from app.services.wallets import get_wallet_or_error

router = APIRouter()


@router.post("/wallets/{wallet_id}/activity/ingest", response_model=list[WalletActivityRead])
def ingest_activity(
    wallet_id: int,
    limit: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[WalletActivity]:
    wallet = get_wallet_or_error(db, wallet_id)
    return ingest_wallet_activity(db, wallet, limit=limit)


@router.get("/wallets/{wallet_id}/activity", response_model=list[WalletActivityRead])
def list_activity(wallet_id: int, db: Session = Depends(get_db)) -> list[WalletActivity]:
    wallet = get_wallet_or_error(db, wallet_id)
    return (
        db.query(WalletActivity)
        .filter(WalletActivity.wallet_id == wallet.id)
        .order_by(WalletActivity.id.desc())
        .all()
    )

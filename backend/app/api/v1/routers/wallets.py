from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.wallet import WalletCreate, WalletRead
from app.services.wallets import create_wallet, get_wallet_or_error, list_wallets

router = APIRouter()


@router.post("/wallets", response_model=WalletRead)
def create_wallet_endpoint(payload: WalletCreate, db: Session = Depends(get_db)) -> WalletRead:
    return create_wallet(db, payload)


@router.get("/wallets", response_model=list[WalletRead])
def list_wallets_endpoint(db: Session = Depends(get_db)) -> list[WalletRead]:
    return list_wallets(db)


@router.get("/wallets/{wallet_id}", response_model=WalletRead)
def get_wallet_endpoint(wallet_id: int, db: Session = Depends(get_db)) -> WalletRead:
    return get_wallet_or_error(db, wallet_id)

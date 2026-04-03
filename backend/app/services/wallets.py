from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.errors import APIError
from app.models.wallet import Wallet
from app.schemas.wallet import WalletCreate


def _normalize_chain(chain: str) -> str:
    return chain.strip().lower()


def _normalize_address(address: str) -> str:
    return address.strip().lower()


def _is_valid_address(chain: str, address: str) -> bool:
    if chain == "ethereum":
        return address.startswith("0x") and len(address) == 42
    return True


def create_wallet(db: Session, payload: WalletCreate) -> Wallet:
    chain = _normalize_chain(payload.chain)
    address = _normalize_address(payload.address)

    if not chain:
        raise HTTPException(status_code=400, detail="Chain is required")

    if not address:
        raise HTTPException(status_code=400, detail="Address is required")

    if not _is_valid_address(chain, address):
        raise HTTPException(status_code=400, detail="Invalid wallet address")

    existing = (
        db.query(Wallet)
        .filter(Wallet.chain == chain, Wallet.address == address)
        .first()
    )

    if existing:
        raise APIError(
            status_code=409,
            code="wallet_exists",
            message="Wallet already exists",
        )

    wallet = Wallet(
        chain=chain,
        address=address,
        label=payload.label,
    )

    db.add(wallet)
    db.commit()
    db.refresh(wallet)

    return wallet


def list_wallets(db: Session):
    return db.query(Wallet).order_by(Wallet.id.asc()).all()


def get_wallet(db: Session, wallet_id: int):
    return db.query(Wallet).filter(Wallet.id == wallet_id).first()


def get_wallet_or_error(db: Session, wallet_id: int):
    wallet = get_wallet(db, wallet_id)
    if wallet is None:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return wallet

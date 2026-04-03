from sqlalchemy import Column, DateTime, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.db.base import Base


class Wallet(Base):
    __tablename__ = "wallets"
    __table_args__ = (
        UniqueConstraint("chain", "address", name="uq_wallet_chain_address"),
    )

    id = Column(Integer, primary_key=True, index=True)
    chain = Column(String, nullable=False, index=True)
    address = Column(String, nullable=False, index=True)
    label = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    scores = relationship("WalletScore", back_populates="wallet")
    signals = relationship("Signal", back_populates="wallet")
    activities = relationship("WalletActivity", back_populates="wallet")

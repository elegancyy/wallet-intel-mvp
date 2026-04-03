from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship
from sqlalchemy.types import JSON

from app.db.base import Base


class WalletActivity(Base):
    __tablename__ = "wallet_activity"

    id = Column(Integer, primary_key=True, index=True)
    wallet_id = Column(Integer, ForeignKey("wallets.id"), nullable=False, index=True)
    chain = Column(String, nullable=False, index=True)
    tx_hash = Column(String, nullable=False, index=True)
    event_type = Column(String, nullable=False)
    direction = Column(String, nullable=False)
    asset = Column(String, nullable=True)
    amount = Column(Float, nullable=True)
    counterparty = Column(String, nullable=True)
    block_number = Column(Integer, nullable=True)
    occurred_at = Column(DateTime(timezone=True), nullable=True)
    raw = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    wallet = relationship("Wallet", back_populates="activities")

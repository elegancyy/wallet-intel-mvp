from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.base import Base


class Signal(Base):
    __tablename__ = "signals"

    id = Column(Integer, primary_key=True, index=True)
    wallet_id = Column(Integer, ForeignKey("wallets.id"), nullable=False, index=True)
    signal_type = Column(String, nullable=False)
    score = Column(Float, nullable=False, default=0.0)
    confidence = Column(Float, nullable=False)
    explanation = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    wallet = relationship("Wallet", back_populates="signals")

    @property
    def wallet_address(self) -> str | None:
        if self.wallet is None:
            return None
        return self.wallet.address

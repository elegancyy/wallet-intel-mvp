from app.db.base import Base
from app.models import wallet, wallet_activity, wallet_score, signal, backtest, paper_trade


def init_db(engine) -> None:
    Base.metadata.create_all(bind=engine)

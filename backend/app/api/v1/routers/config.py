from fastapi import APIRouter

from app.core.config import settings
from app.schemas.config import AppFlags, ConfigRead

router = APIRouter()


@router.get("/config", response_model=ConfigRead)
def get_config() -> ConfigRead:
    providers: dict[str, list[str]] = {chain: [] for chain in settings.ALLOWED_CHAINS}
    if "ethereum" in providers and settings.ALCHEMY_API_KEY:
        providers["ethereum"].append("alchemy")

    flags = AppFlags(
        mock_scoring=True,
        mock_signals=True,
        mock_backtesting=True,
        mock_paper_trading=True,
        paper_trading_only=True,
        read_only_ingestion=True,
    )

    return ConfigRead(
        allowed_chains=settings.ALLOWED_CHAINS,
        providers=providers,
        ethereum_ingestion_configured=bool(settings.ALCHEMY_API_KEY),
        app_flags=flags,
    )

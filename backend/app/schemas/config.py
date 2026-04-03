from pydantic import BaseModel


class AppFlags(BaseModel):
    mock_scoring: bool
    mock_signals: bool
    mock_backtesting: bool
    mock_paper_trading: bool
    paper_trading_only: bool
    read_only_ingestion: bool


class ConfigRead(BaseModel):
    allowed_chains: list[str]
    providers: dict[str, list[str]]
    ethereum_ingestion_configured: bool
    app_flags: AppFlags

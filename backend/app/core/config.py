from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@db:5432/walletintel"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]
    ALLOWED_CHAINS: list[str] = ["ethereum", "solana"]

    ALCHEMY_API_KEY: str | None = None
    ALCHEMY_BASE_URL: str = "https://eth-mainnet.g.alchemy.com/v2"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def split_origins(cls, value):
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @field_validator("ALLOWED_CHAINS", mode="before")
    @classmethod
    def split_chains(cls, value):
        if isinstance(value, str):
            return [item.strip().lower() for item in value.split(",") if item.strip()]
        return value


settings = Settings()

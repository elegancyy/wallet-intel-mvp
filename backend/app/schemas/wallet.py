from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator


class WalletCreate(BaseModel):
    chain: str
    address: str
    label: Optional[str] = None

    @field_validator("chain", "address", "label", mode="before")
    @classmethod
    def strip_strings(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value


class WalletRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    chain: str
    address: str
    label: Optional[str] = None
    created_at: datetime

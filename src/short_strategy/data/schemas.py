from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ContractPayload(BaseModel):
    model_config = ConfigDict(extra="ignore")

    symbol: str = Field(min_length=1)
    listing_date_str: str

    @field_validator("listing_date_str")
    @classmethod
    def validate_listing_date_str(cls, value: str) -> str:
        datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        return value


class KlineRowPayload(BaseModel):
    model_config = ConfigDict(extra="ignore")

    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class FundingRatePayload(BaseModel):
    model_config = ConfigDict(extra="ignore")

    fundingTime: datetime
    fundingRate: float


class ExchangeInfoPayload(BaseModel):
    model_config = ConfigDict(extra="ignore")

    symbol: str
    status: str


class ApiCallResult(BaseModel):
    model_config = ConfigDict(extra="allow")

    payload: Any

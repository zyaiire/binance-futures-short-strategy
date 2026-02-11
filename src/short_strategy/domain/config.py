from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, Field

from short_strategy.config.settings import get_settings


class BacktestConfig(BaseModel):
    """Core strategy + data runtime config."""

    model_config = ConfigDict(extra="forbid")

    DAYS_AFTER_LISTING: int = Field(default=3, ge=1)
    LOOKBACK_DAYS: int = Field(default=3, ge=1)
    PRICE_PERCENTILE: float = Field(default=95.0, ge=0.0, le=100.0)
    MIN_FUNDING_RATE: float = 0.0

    TAKE_PROFIT_PCT: float = Field(default=30.0, gt=0.0)
    STOP_LOSS_PCT: float = Field(default=15.0, gt=0.0)
    MAX_HOLDING_DAYS: int = Field(default=30, ge=1)

    DATA_CACHE_DIR: str = "data_cache"
    RATE_LIMIT_DELAY: float = Field(default=0.1, ge=0.0)
    BINANCE_API_KEY: Optional[str] = None
    BINANCE_API_SECRET: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()

    @classmethod
    def from_runtime_settings(cls) -> "BacktestConfig":
        settings = get_settings()
        return cls(
            DAYS_AFTER_LISTING=settings.strategy.days_after_listing,
            LOOKBACK_DAYS=settings.strategy.lookback_days,
            PRICE_PERCENTILE=settings.strategy.price_percentile,
            MIN_FUNDING_RATE=settings.strategy.min_funding_rate,
            TAKE_PROFIT_PCT=settings.strategy.take_profit_pct,
            STOP_LOSS_PCT=settings.strategy.stop_loss_pct,
            MAX_HOLDING_DAYS=settings.strategy.max_holding_days,
            DATA_CACHE_DIR=settings.binance.default.cache_dir,
            RATE_LIMIT_DELAY=settings.binance.default.rate_limit_delay,
            BINANCE_API_KEY=settings.binance.default.api_key,
            BINANCE_API_SECRET=settings.binance.default.api_secret,
        )


DEFAULT_CONFIG = BacktestConfig.from_runtime_settings()

OPTIMIZATION_GRID = {
    "DAYS_AFTER_LISTING": [15, 20, 25],
    "LOOKBACK_DAYS": [15, 20, 25],
    "PRICE_PERCENTILE": [88.0, 90.0, 92.0, 95.0],
    "MIN_FUNDING_RATE": [-0.01, 0.0, 0.01],
    "TAKE_PROFIT_PCT": [15.0, 18.0, 20.0, 22.0],
    "STOP_LOSS_PCT": [7.0, 8.0, 9.0, 10.0],
    "MAX_HOLDING_DAYS": [20, 25, 30],
}

CONSERVATIVE_CONFIG = DEFAULT_CONFIG.model_copy(
    update={
        "DAYS_AFTER_LISTING": 20,
        "LOOKBACK_DAYS": 20,
        "PRICE_PERCENTILE": 95.0,
        "MIN_FUNDING_RATE": 0.0,
        "TAKE_PROFIT_PCT": 20.0,
        "STOP_LOSS_PCT": 8.0,
        "MAX_HOLDING_DAYS": 25,
    }
)

AGGRESSIVE_CONFIG = DEFAULT_CONFIG.model_copy(
    update={
        "DAYS_AFTER_LISTING": 25,
        "LOOKBACK_DAYS": 15,
        "PRICE_PERCENTILE": 92.0,
        "MIN_FUNDING_RATE": 0.01,
        "TAKE_PROFIT_PCT": 18.0,
        "STOP_LOSS_PCT": 9.0,
        "MAX_HOLDING_DAYS": 20,
    }
)

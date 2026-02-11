from functools import lru_cache
from pathlib import Path
from typing import Any, Optional, Union

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class StrategySettings(BaseModel):
    days_after_listing: int = Field(default=3, ge=1)
    lookback_days: int = Field(default=3, ge=1)
    price_percentile: float = Field(default=95.0, ge=0.0, le=100.0)
    min_funding_rate: float = Field(default=0.0)
    take_profit_pct: float = Field(default=30.0, gt=0.0)
    stop_loss_pct: float = Field(default=15.0, gt=0.0)
    max_holding_days: int = Field(default=30, ge=1)


class BinanceDefaultSettings(BaseModel):
    rate_limit_delay: float = Field(default=0.1, ge=0.0)
    cache_dir: str = "data_cache"
    api_key: Optional[str] = None
    api_secret: Optional[str] = None


class BinanceSettings(BaseModel):
    default: BinanceDefaultSettings = Field(default_factory=BinanceDefaultSettings)


class LoggingSettings(BaseModel):
    level: str = "INFO"
    format: str = "[{time}] {level}: {message}"
    enable_file: bool = True
    file: Optional[str] = "logs/short_strategy.log"
    rotation: str = "10 MB"
    retention: str = "30 days"


class AppSettings(BaseModel):
    strategy: StrategySettings = Field(default_factory=StrategySettings)
    binance: BinanceSettings = Field(default_factory=BinanceSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)


class StrategyEnvOverrides(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="STRATEGY_", extra="ignore")

    days_after_listing: Optional[int] = None
    lookback_days: Optional[int] = None
    price_percentile: Optional[float] = None
    min_funding_rate: Optional[float] = None
    take_profit_pct: Optional[float] = None
    stop_loss_pct: Optional[float] = None
    max_holding_days: Optional[int] = None


class BinanceEnvOverrides(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="BINANCE_", extra="ignore")

    rate_limit_delay: Optional[float] = None
    cache_dir: Optional[str] = None
    api_key: Optional[str] = None
    api_secret: Optional[str] = None


class LoggingEnvOverrides(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LOGGING_", extra="ignore")

    level: Optional[str] = None
    format: Optional[str] = None
    enable_file: Optional[bool] = None
    file: Optional[str] = None
    rotation: Optional[str] = None
    retention: Optional[str] = None


def _default_yaml_path() -> Path:
    return Path(__file__).resolve().with_name("strategy.yaml")


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}

    with path.open("r", encoding="utf-8") as f:
        payload = yaml.safe_load(f) or {}

    if not isinstance(payload, dict):
        raise ValueError(f"Invalid YAML root at {path}: expected mapping")
    return payload


def _non_none(values: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in values.items() if value is not None}


def load_settings(config_path: Optional[Union[str, Path]] = None) -> AppSettings:
    yaml_path = Path(config_path) if config_path else _default_yaml_path()
    yaml_data = _read_yaml(yaml_path)

    settings = AppSettings.model_validate(yaml_data)

    strategy_override = _non_none(StrategyEnvOverrides().model_dump())
    if strategy_override:
        settings.strategy = settings.strategy.model_copy(update=strategy_override)

    binance_override = _non_none(BinanceEnvOverrides().model_dump())
    if binance_override:
        settings.binance.default = settings.binance.default.model_copy(update=binance_override)

    logging_override = _non_none(LoggingEnvOverrides().model_dump())
    if logging_override:
        settings.logging = settings.logging.model_copy(update=logging_override)

    return settings


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    return load_settings()

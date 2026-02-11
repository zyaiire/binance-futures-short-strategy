from datetime import datetime, timedelta
from typing import Any, Optional

import numpy as np
import pandas as pd

from short_strategy.domain.config import BacktestConfig
from short_strategy.domain.models import ExitReason, Position
from short_strategy.strategy.exit_rule import evaluate_exit_reason


def _coerce_datetime(value: Any) -> datetime:
    ts = pd.to_datetime(value)
    if pd.isna(ts):
        raise ValueError("Invalid datetime value in market data")
    return ts.to_pydatetime()


class BacktestEngine:
    """Pure backtest simulation engine for one symbol at a time."""

    def __init__(self, config: BacktestConfig) -> None:
        self.config = config

    def simulate_symbol(
        self,
        symbol: str,
        listing_date: datetime,
        klines: pd.DataFrame,
        funding_rates: Optional[pd.DataFrame] = None,
    ) -> list[Position]:
        if len(klines) == 0:
            return []

        rates = funding_rates if funding_rates is not None else pd.DataFrame()
        positions: list[Position] = []
        current_position: Optional[Position] = None

        for _, row in klines.iterrows():
            current_date = _coerce_datetime(row["timestamp"])
            current_price = float(row["close"])

            if current_position is not None:
                exit_reason = evaluate_exit_reason(current_position, current_date, current_price, self.config)
                if exit_reason:
                    current_position.close(current_date, current_price, exit_reason)
                    positions.append(current_position)
                    current_position = None

            if current_position is not None:
                continue

            days_since_listing = (current_date - listing_date).days
            if days_since_listing < self.config.DAYS_AFTER_LISTING:
                continue

            lookback_start = current_date - timedelta(days=self.config.LOOKBACK_DAYS)
            recent_klines = klines[(klines["timestamp"] >= lookback_start) & (klines["timestamp"] <= current_date)]

            if len(recent_klines) < self.config.LOOKBACK_DAYS * 0.8:
                continue

            price_percentile = float(np.percentile(recent_klines["high"], self.config.PRICE_PERCENTILE))
            if current_price < price_percentile:
                continue

            if len(rates) > 0:
                rates_before = rates[rates["fundingTime"] <= current_date]
                funding_rate = float(rates_before.iloc[-1]["fundingRate"]) if len(rates_before) > 0 else 0.0
            else:
                funding_rate = 0.0

            if funding_rate <= self.config.MIN_FUNDING_RATE:
                continue

            current_position = Position(symbol=symbol, entry_date=current_date, entry_price=current_price)

        if current_position is not None and len(klines) > 0:
            last_row = klines.iloc[-1]
            last_timestamp = _coerce_datetime(last_row["timestamp"])
            current_position.close(last_timestamp, float(last_row["close"]), ExitReason.TIMEOUT)
            positions.append(current_position)

        return positions

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

import numpy as np
import pandas as pd

from short_strategy.domain.config import BacktestConfig
from short_strategy.domain.models import Signal


@dataclass(frozen=True)
class EntryContext:
    symbol: str
    listing_date: datetime
    klines: pd.DataFrame
    funding_rates: pd.DataFrame
    now: datetime


class EntryRule:
    def __init__(self, config: BacktestConfig):
        self.config = config

    def evaluate(self, ctx: EntryContext) -> Optional[Signal]:
        if len(ctx.klines) == 0:
            return None

        days_since_listing = (ctx.now - ctx.listing_date).days
        if days_since_listing < self.config.DAYS_AFTER_LISTING:
            return None

        current_price = float(ctx.klines.iloc[-1]["close"])
        lookback_start = ctx.now - timedelta(days=self.config.LOOKBACK_DAYS)
        recent_klines = ctx.klines[(ctx.klines["timestamp"] >= lookback_start) & (ctx.klines["timestamp"] <= ctx.now)]

        if len(recent_klines) < self.config.LOOKBACK_DAYS * 0.8:
            return None

        price_percentile = float(np.percentile(recent_klines["high"], self.config.PRICE_PERCENTILE))
        if current_price < price_percentile:
            return None

        if len(ctx.funding_rates) > 0:
            rates_before = ctx.funding_rates[ctx.funding_rates["fundingTime"] <= ctx.now]
            funding_rate = float(rates_before.iloc[-1]["fundingRate"]) if len(rates_before) > 0 else 0.0
        else:
            funding_rate = 0.0

        if funding_rate <= self.config.MIN_FUNDING_RATE:
            return None

        return Signal(
            symbol=ctx.symbol,
            price=current_price,
            timestamp=ctx.now,
            funding_rate=funding_rate,
            price_percentile=price_percentile,
            days_since_listing=days_since_listing,
        )


def evaluate_entry_signal(
    symbol: str,
    listing_date: datetime,
    klines: pd.DataFrame,
    funding_rates: pd.DataFrame,
    config: BacktestConfig,
    now: Optional[datetime] = None,
) -> Optional[Signal]:
    now = now or datetime.now()
    return EntryRule(config).evaluate(
        EntryContext(
            symbol=symbol,
            listing_date=listing_date,
            klines=klines,
            funding_rates=funding_rates,
            now=now,
        )
    )

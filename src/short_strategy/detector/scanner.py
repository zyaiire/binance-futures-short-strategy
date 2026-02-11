from datetime import datetime
from typing import Optional

import pandas as pd

from short_strategy.domain.config import BacktestConfig
from short_strategy.domain.models import Contract, Signal
from short_strategy.strategy.entry_rule import EntryContext, EntryRule


class SignalScanner:
    """Reusable scanner for one contract's market data."""

    def __init__(self, config: BacktestConfig) -> None:
        self._entry_rule = EntryRule(config)

    def scan_contract(
        self,
        contract: Contract,
        klines: pd.DataFrame,
        funding_rates: pd.DataFrame,
        now: datetime,
    ) -> Optional[Signal]:
        return self._entry_rule.evaluate(
            EntryContext(
                symbol=contract.symbol,
                listing_date=contract.listing_date,
                klines=klines,
                funding_rates=funding_rates,
                now=now,
            )
        )

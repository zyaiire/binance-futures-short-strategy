from datetime import datetime
from typing import Optional, cast

import pandas as pd

from short_strategy.data.contracts_repository import ContractsRepository
from short_strategy.data.market_data_repository import DataFetcher
from short_strategy.domain.models import Contract
from short_strategy.services.data_loader import DataLoader


class _StubContractsRepo:
    def load(self, year: Optional[int] = None) -> list[Contract]:
        _ = year
        return [
            Contract(symbol="AAAUSDT", listing_date=datetime(2025, 1, 1)),
            Contract(symbol="MISSUSDT", listing_date=datetime(2025, 1, 2)),
        ]


class _StubDataFetcher:
    def load_cached_data(self, symbol: str, listing_date: datetime, end_date: Optional[datetime] = None):
        _ = listing_date
        _ = end_date
        if symbol == "MISSUSDT":
            return None, None

        klines = pd.DataFrame(
            {
                "timestamp": [datetime(2025, 1, 5)],
                "high": [100.0],
                "close": [100.0],
            }
        )
        return klines, None


def test_iter_contract_data_skips_missing_kline() -> None:
    loader = DataLoader(
        contracts_repo=cast(ContractsRepository, _StubContractsRepo()),
        data_fetcher=cast(DataFetcher, _StubDataFetcher()),
    )

    bundles = list(loader.iter_contract_data())

    assert len(bundles) == 1
    assert bundles[0].contract.symbol == "AAAUSDT"
    assert len(bundles[0].funding_rates) == 0

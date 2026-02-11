from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Iterator, Optional

import pandas as pd

from short_strategy.data.contracts_repository import ContractsRepository
from short_strategy.data.market_data_repository import DataFetcher
from short_strategy.domain.models import Contract


@dataclass(frozen=True)
class ContractDataBundle:
    contract: Contract
    klines: pd.DataFrame
    funding_rates: pd.DataFrame


class DataLoader:
    """Shared contract + market data loader for backtest and signal flows."""

    def __init__(self, contracts_repo: ContractsRepository, data_fetcher: DataFetcher) -> None:
        self.contracts_repo = contracts_repo
        self.data_fetcher = data_fetcher

    def load_contracts(self, year: Optional[int] = None) -> list[Contract]:
        return self.contracts_repo.load(year)

    def load_cached_data(
        self,
        symbol: str,
        listing_date: datetime,
        now: Optional[datetime] = None,
    ) -> tuple[Optional[pd.DataFrame], pd.DataFrame]:
        klines, funding_rates = self.data_fetcher.load_cached_data(
            symbol=symbol,
            listing_date=listing_date,
            end_date=now,
        )
        if klines is None:
            return None, pd.DataFrame()

        normalized_funding = funding_rates if funding_rates is not None else pd.DataFrame()
        return klines, normalized_funding

    def iter_contract_data(
        self,
        contracts: Optional[Iterable[Contract]] = None,
        year: Optional[int] = None,
        now: Optional[datetime] = None,
    ) -> Iterator[ContractDataBundle]:
        contracts_to_scan = contracts if contracts is not None else self.load_contracts(year)

        for contract in contracts_to_scan:
            klines, funding_rates = self.load_cached_data(
                symbol=contract.symbol,
                listing_date=contract.listing_date,
                now=now,
            )
            if klines is None or len(klines) == 0:
                continue

            yield ContractDataBundle(
                contract=contract,
                klines=klines,
                funding_rates=funding_rates,
            )

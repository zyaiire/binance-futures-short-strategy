from datetime import datetime
from typing import Optional

from short_strategy.data.contracts_repository import ContractsRepository
from short_strategy.data.market_data_repository import DataFetcher
from short_strategy.detector.scanner import SignalScanner
from short_strategy.domain.config import BacktestConfig, DEFAULT_CONFIG
from short_strategy.domain.models import Contract, Signal
from short_strategy.services.data_loader import DataLoader


class SignalService:
    def __init__(
        self,
        config: BacktestConfig = DEFAULT_CONFIG,
        contracts_repo: Optional[ContractsRepository] = None,
        data_fetcher: Optional[DataFetcher] = None,
        data_loader: Optional[DataLoader] = None,
        scanner: Optional[SignalScanner] = None,
    ) -> None:
        self.config = config

        resolved_contracts_repo = contracts_repo or ContractsRepository(rate_limit_delay=config.RATE_LIMIT_DELAY)
        resolved_data_fetcher = data_fetcher or DataFetcher(
            cache_dir=config.DATA_CACHE_DIR,
            rate_limit_delay=config.RATE_LIMIT_DELAY,
            api_key=config.BINANCE_API_KEY,
            api_secret=config.BINANCE_API_SECRET,
        )

        self.data_loader = data_loader or DataLoader(
            contracts_repo=resolved_contracts_repo,
            data_fetcher=resolved_data_fetcher,
        )
        self.scanner = scanner or SignalScanner(config=config)

        # Backward-compatible attributes.
        self.contracts_repo = self.data_loader.contracts_repo
        self.data_fetcher = self.data_loader.data_fetcher

    def load_contracts(self, year: Optional[int] = None) -> list[Contract]:
        return self.data_loader.load_contracts(year)

    def scan(
        self,
        contracts: Optional[list[Contract]] = None,
        year: Optional[int] = None,
        now: Optional[datetime] = None,
    ) -> list[Signal]:
        now_dt = now or datetime.now()
        contracts_to_scan = contracts if contracts is not None else self.load_contracts(year)
        signals: list[Signal] = []

        for bundle in self.data_loader.iter_contract_data(contracts=contracts_to_scan, now=now_dt):
            signal = self.scanner.scan_contract(
                contract=bundle.contract,
                klines=bundle.klines,
                funding_rates=bundle.funding_rates,
                now=now_dt,
            )
            if signal:
                signals.append(signal)

        return signals

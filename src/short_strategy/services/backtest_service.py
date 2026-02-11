from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import pandas as pd

from short_strategy.backtest.analyzer import BacktestAnalyzer
from short_strategy.backtest.engine import BacktestEngine
from short_strategy.backtest.models import BacktestReport
from short_strategy.data.contracts_repository import ContractsRepository
from short_strategy.data.market_data_repository import DataFetcher
from short_strategy.domain.config import BacktestConfig, DEFAULT_CONFIG
from short_strategy.domain.models import Contract, Position
from short_strategy.services.data_loader import DataLoader


class BacktestService:
    """Backtest orchestration service: loader + engine + analyzer."""

    def __init__(
        self,
        config: BacktestConfig = DEFAULT_CONFIG,
        contracts_repo: Optional[ContractsRepository] = None,
        data_fetcher: Optional[DataFetcher] = None,
        data_loader: Optional[DataLoader] = None,
        engine: Optional[BacktestEngine] = None,
        analyzer: Optional[BacktestAnalyzer] = None,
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
        self.engine = engine or BacktestEngine(config=config)
        self.analyzer = analyzer or BacktestAnalyzer()

        # Backward-compatible attributes for callers that access repos directly.
        self.contracts_repo = self.data_loader.contracts_repo
        self.data_fetcher = self.data_loader.data_fetcher

    def load_contracts(self, year: Optional[int] = None) -> list[Contract]:
        return self.data_loader.load_contracts(year)

    def load_cached_data(self, symbol: str, listing_date: datetime, now: Optional[datetime] = None):
        klines, funding_rates = self.data_loader.load_cached_data(symbol, listing_date, now=now)
        if klines is None:
            return None, None
        return klines, funding_rates

    def backtest_symbol(
        self,
        symbol: str,
        listing_date: datetime,
        klines: pd.DataFrame,
        funding_rates: Optional[pd.DataFrame] = None,
    ) -> list[Position]:
        return self.engine.simulate_symbol(
            symbol=symbol,
            listing_date=listing_date,
            klines=klines,
            funding_rates=funding_rates,
        )

    def run(
        self,
        contracts: Optional[list[Contract]] = None,
        year: Optional[int] = None,
        now: Optional[datetime] = None,
    ) -> BacktestReport:
        contracts_to_run = contracts if contracts is not None else self.load_contracts(year)
        all_positions: list[Position] = []

        for bundle in self.data_loader.iter_contract_data(contracts=contracts_to_run, now=now):
            all_positions.extend(
                self.engine.simulate_symbol(
                    symbol=bundle.contract.symbol,
                    listing_date=bundle.contract.listing_date,
                    klines=bundle.klines,
                    funding_rates=bundle.funding_rates,
                )
            )

        metrics = self.analyzer.calculate_metrics(all_positions)
        return BacktestReport(positions=all_positions, metrics=metrics)

    @staticmethod
    def calculate_metrics(positions: list[Position]) -> dict[str, Any]:
        return BacktestAnalyzer.calculate_metrics(positions)

    @staticmethod
    def export_positions(positions: list[Position], output_path: str = "full_backtest_results.csv") -> Path:
        return BacktestAnalyzer.export_positions(positions, output_path=output_path)

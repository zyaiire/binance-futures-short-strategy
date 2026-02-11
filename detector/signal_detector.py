#!/usr/bin/env python3
"""Compatibility adapter for signal detection."""

import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from short_strategy.data.contracts_repository import ContractsRepository  # noqa: E402
from short_strategy.data.market_data_repository import DataFetcher  # noqa: E402
from short_strategy.domain.config import BacktestConfig, DEFAULT_CONFIG  # noqa: E402
from short_strategy.domain.models import Contract  # noqa: E402
from short_strategy.services.data_loader import DataLoader  # noqa: E402
from short_strategy.services.signal_service import SignalService  # noqa: E402
from short_strategy.strategy.entry_rule import evaluate_entry_signal  # noqa: E402


class SignalDetector:
    """Backwards-compatible detector interface."""

    def __init__(self, config: BacktestConfig = None):
        self.config = config or DEFAULT_CONFIG
        self.contracts_repo = ContractsRepository(root_dir=PROJECT_ROOT, rate_limit_delay=self.config.RATE_LIMIT_DELAY)
        self.data_fetcher = DataFetcher(
            cache_dir=self.config.DATA_CACHE_DIR,
            rate_limit_delay=self.config.RATE_LIMIT_DELAY,
            api_key=self.config.BINANCE_API_KEY,
            api_secret=self.config.BINANCE_API_SECRET,
        )
        self.data_loader = DataLoader(
            contracts_repo=self.contracts_repo,
            data_fetcher=self.data_fetcher,
        )
        self.signal_service = SignalService(config=self.config, data_loader=self.data_loader)

    def load_contracts(self) -> List[Dict]:
        contracts = self.data_loader.load_contracts()
        return [
            {
                "symbol": item.symbol,
                "listing_date": item.listing_date,
                "listing_date_str": item.listing_date_str,
            }
            for item in contracts
        ]

    def load_cached_data(
        self,
        symbol: str,
        listing_date: datetime,
    ) -> Tuple[Optional[pd.DataFrame], Optional[pd.DataFrame]]:
        klines, funding_rates = self.data_loader.load_cached_data(symbol=symbol, listing_date=listing_date)
        if klines is None:
            return None, None
        return klines, funding_rates

    def check_entry_signal(
        self,
        symbol: str,
        listing_date: datetime,
        klines: pd.DataFrame,
        funding_rates: Optional[pd.DataFrame],
    ) -> Optional[Dict]:
        rates = funding_rates if funding_rates is not None else pd.DataFrame()
        signal = evaluate_entry_signal(
            symbol=symbol,
            listing_date=listing_date,
            klines=klines,
            funding_rates=rates,
            config=self.config,
            now=datetime.now(),
        )
        return signal.to_dict() if signal else None

    @staticmethod
    def _to_contract(item: Dict[str, Any]) -> Contract:
        listing_raw = item["listing_date"]
        listing_date = listing_raw if isinstance(listing_raw, datetime) else pd.to_datetime(listing_raw).to_pydatetime()
        return Contract(symbol=item["symbol"], listing_date=listing_date)

    def scan_all_symbols(self, contracts: Optional[List[Dict]] = None) -> List[Dict]:
        if contracts is None:
            return [item.to_dict() for item in self.signal_service.scan()]

        scoped_contracts = [self._to_contract(item) for item in contracts]
        return [item.to_dict() for item in self.signal_service.scan(contracts=scoped_contracts)]


def main():
    detector = SignalDetector()
    print(f"\n检测到 {len(detector.scan_all_symbols())} 个交易信号")


if __name__ == "__main__":
    main()

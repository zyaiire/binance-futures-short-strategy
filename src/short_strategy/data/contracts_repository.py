import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Iterable, Optional, Union, cast

import ccxt

from short_strategy.data.schemas import ContractPayload, ExchangeInfoPayload
from short_strategy.domain.models import Contract


class ContractsRepository:
    """Load/save/refresh contracts universe via CCXT."""

    def __init__(self, root_dir: Union[str, Path] = ".", rate_limit_delay: float = 0.1) -> None:
        self.root_dir = Path(root_dir)
        self.rate_limit_delay = rate_limit_delay
        self.exchange = ccxt.binance(
            {
                "enableRateLimit": True,
                "rateLimit": max(1, int(rate_limit_delay * 1000)),
                "options": {"defaultType": "future"},
            }
        )

    def _public_call(self, method_name: str, params: Optional[dict[str, Any]] = None) -> Any:
        method = cast(Callable[..., Any], getattr(self.exchange, method_name))
        if params is None:
            return method()
        return method(params)

    def _contracts_file(self, year: int) -> Path:
        return self.root_dir / f"binance_new_contracts_{year}.json"

    def _contracts_csv_file(self, year: int) -> Path:
        return self.root_dir / f"binance_new_contracts_{year}.csv"

    def resolve_contracts_file(self, year: Optional[int] = None) -> Path:
        if year is not None:
            path = self._contracts_file(year)
            if path.exists():
                return path

        candidates = sorted(self.root_dir.glob("binance_new_contracts_*.json"))
        if candidates:
            return candidates[-1]

        if year is None:
            year = datetime.now().year
        return self._contracts_file(year)

    def load(self, year: Optional[int] = None) -> list[Contract]:
        path = self.resolve_contracts_file(year)
        if not path.exists():
            raise FileNotFoundError(f"Contracts file not found: {path}")

        with path.open("r", encoding="utf-8") as f:
            raw_contracts = json.load(f)

        contracts: list[Contract] = []
        for item in raw_contracts:
            payload = ContractPayload.model_validate(item)
            listing_date = datetime.strptime(payload.listing_date_str, "%Y-%m-%d %H:%M:%S")
            contracts.append(Contract(symbol=payload.symbol, listing_date=listing_date))
        return contracts

    def save(self, contracts: Iterable[Contract], year: int) -> None:
        contracts_sorted = sorted(contracts, key=lambda c: c.listing_date)
        json_data = [
            {
                "symbol": contract.symbol,
                "listing_date": contract.listing_date.isoformat(sep=" "),
                "listing_date_str": contract.listing_date_str,
            }
            for contract in contracts_sorted
        ]

        json_path = self._contracts_file(year)
        with json_path.open("w", encoding="utf-8") as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)

        csv_path = self._contracts_csv_file(year)
        with csv_path.open("w", encoding="utf-8") as f:
            f.write("序号,币种,上线时间\n")
            for idx, contract in enumerate(contracts_sorted, start=1):
                f.write(f"{idx},{contract.symbol},{contract.listing_date_str}\n")

    def refresh_from_exchange(self, year: Optional[int] = None, delay_seconds: float = 0.1) -> list[Contract]:
        if year is None:
            year = datetime.now().year
        year_start = datetime(year, 1, 1)

        symbols = self._fetch_all_futures_symbols()
        new_contracts: list[Contract] = []

        for symbol in symbols:
            listing_date = self._fetch_listing_date(symbol)
            if listing_date and listing_date >= year_start:
                new_contracts.append(Contract(symbol=symbol, listing_date=listing_date))
            time.sleep(delay_seconds)

        new_contracts.sort(key=lambda c: c.listing_date)
        self.save(new_contracts, year)
        return new_contracts

    def _fetch_all_futures_symbols(self) -> list[str]:
        data = self._public_call("fapiPublicGetExchangeInfo")
        symbols = []
        for item in data.get("symbols", []):
            payload = ExchangeInfoPayload.model_validate(item)
            if payload.status == "TRADING":
                symbols.append(payload.symbol)
        return symbols

    def _fetch_listing_date(self, symbol: str) -> Optional[datetime]:
        params = {"symbol": symbol, "interval": "1d", "startTime": 0, "limit": 1}
        payload = self._public_call("fapiPublicGetKlines", params)
        if not payload:
            return None
        timestamp_ms = int(payload[0][0])
        return datetime.fromtimestamp(timestamp_ms / 1000)

import time
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, cast

import ccxt
import pandas as pd

from short_strategy.data.schemas import FundingRatePayload, KlineRowPayload


class DataFetcher:
    """Market data access with CCXT + cache + retry."""

    def __init__(
        self,
        cache_dir: str = "data_cache",
        max_retries: int = 3,
        rate_limit_delay: float = 0.1,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
    ):
        self.cache_dir = Path(cache_dir)
        self.max_retries = max_retries
        self.rate_limit_delay = rate_limit_delay

        exchange_config = {
            "enableRateLimit": True,
            "rateLimit": max(1, int(rate_limit_delay * 1000)),
            "options": {"defaultType": "future"},
        }
        if api_key:
            exchange_config["apiKey"] = api_key
        if api_secret:
            exchange_config["secret"] = api_secret

        self.exchange = ccxt.binance(cast(Any, exchange_config))

        (self.cache_dir / "klines").mkdir(parents=True, exist_ok=True)
        (self.cache_dir / "funding_rates").mkdir(parents=True, exist_ok=True)

    def _public_call(self, method_name: str, params: dict, retry_count: int = 0):
        method = getattr(self.exchange, method_name, None)
        if method is None:
            raise RuntimeError(f"CCXT method not available: {method_name}")

        try:
            return method(params)
        except Exception:
            if retry_count < self.max_retries:
                time.sleep((retry_count + 1) * 2)
                return self._public_call(method_name, params, retry_count + 1)
            return None

    @staticmethod
    def _date_token(dt: datetime) -> str:
        return dt.strftime("%Y%m%d")

    def _cache_file(self, category: str, symbol: str, start_date: datetime, end_date: datetime) -> Path:
        start_token = self._date_token(start_date)
        end_token = self._date_token(end_date)
        return self.cache_dir / category / f"{symbol}_{start_token}_{end_token}.csv"

    def _latest_cache_file(self, category: str, symbol: str, start_date: datetime) -> Optional[Path]:
        start_token = self._date_token(start_date)
        candidates = sorted((self.cache_dir / category).glob(f"{symbol}_{start_token}_*.csv"))
        return candidates[-1] if candidates else None

    def _build_klines_df(self, rows: list[list]) -> pd.DataFrame:
        records = []
        for row in rows:
            record = {
                "timestamp": pd.to_datetime(int(row[0]), unit="ms"),
                "open": float(row[1]),
                "high": float(row[2]),
                "low": float(row[3]),
                "close": float(row[4]),
                "volume": float(row[5]),
                "close_time": row[6],
                "quote_volume": row[7],
                "trades": row[8],
                "taker_buy_base": row[9],
                "taker_buy_quote": row[10],
                "ignore": row[11] if len(row) > 11 else None,
            }
            validated = KlineRowPayload.model_validate(record)
            records.append({**record, **validated.model_dump()})

        return pd.DataFrame(records)

    def _build_funding_df(self, rows: list[dict]) -> pd.DataFrame:
        records = []
        for row in rows:
            record = {
                "symbol": row.get("symbol"),
                "fundingTime": pd.to_datetime(int(row["fundingTime"]), unit="ms"),
                "fundingRate": float(row["fundingRate"]) * 100,
            }
            validated = FundingRatePayload.model_validate(record)
            records.append({**record, **validated.model_dump()})

        return pd.DataFrame(records)

    def get_klines(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        interval: str = "1d",
        use_cache: bool = True,
    ) -> pd.DataFrame:
        cache_file = self._cache_file("klines", symbol, start_date, end_date)
        if use_cache and cache_file.exists():
            df = pd.read_csv(cache_file)
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            return df

        start_ts = int(start_date.timestamp() * 1000)
        end_ts = int(end_date.timestamp() * 1000)
        all_rows: list[list] = []
        cursor = start_ts

        while cursor < end_ts:
            payload = self._public_call(
                "fapiPublicGetKlines",
                {
                    "symbol": symbol,
                    "interval": interval,
                    "startTime": cursor,
                    "endTime": end_ts,
                    "limit": 1500,
                },
            )
            if payload is None:
                break
            if not payload:
                break

            all_rows.extend(payload)
            cursor = int(payload[-1][0]) + 1
            time.sleep(self.rate_limit_delay)

        if not all_rows:
            return pd.DataFrame()

        df = self._build_klines_df(all_rows)
        df.to_csv(cache_file, index=False)
        return df

    def get_funding_rates(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        use_cache: bool = True,
    ) -> pd.DataFrame:
        cache_file = self._cache_file("funding_rates", symbol, start_date, end_date)
        if use_cache and cache_file.exists():
            df = pd.read_csv(cache_file)
            df["fundingTime"] = pd.to_datetime(df["fundingTime"])
            return df

        start_ts = int(start_date.timestamp() * 1000)
        end_ts = int(end_date.timestamp() * 1000)
        all_rows: list[dict] = []
        cursor = start_ts

        while cursor < end_ts:
            payload = self._public_call(
                "fapiPublicGetFundingRate",
                {
                    "symbol": symbol,
                    "startTime": cursor,
                    "endTime": end_ts,
                    "limit": 1000,
                },
            )
            if payload is None:
                break
            if not payload:
                break

            all_rows.extend(payload)
            cursor = int(payload[-1]["fundingTime"]) + 1
            time.sleep(self.rate_limit_delay)

        if not all_rows:
            return pd.DataFrame()

        df = self._build_funding_df(all_rows)
        df.to_csv(cache_file, index=False)
        return df

    def load_cached_data(self, symbol: str, listing_date: datetime, end_date: Optional[datetime] = None):
        end_date = end_date or datetime.now()

        kline_file = self._cache_file("klines", symbol, listing_date, end_date)
        if not kline_file.exists():
            fallback = self._latest_cache_file("klines", symbol, listing_date)
            if fallback is None:
                return None, None
            kline_file = fallback

        klines = pd.read_csv(kline_file)
        klines["timestamp"] = pd.to_datetime(klines["timestamp"])

        funding_file = self._cache_file("funding_rates", symbol, listing_date, end_date)
        if not funding_file.exists():
            funding_file = self._latest_cache_file("funding_rates", symbol, listing_date)

        if funding_file and funding_file.exists():
            funding_rates = pd.read_csv(funding_file)
            funding_rates["fundingTime"] = pd.to_datetime(funding_rates["fundingTime"])
        else:
            funding_rates = pd.DataFrame()

        return klines, funding_rates

    def fetch_all_contracts_data(self, contracts, end_date: Optional[datetime] = None):
        end_date = end_date or datetime.now()
        stats = {"cached": 0, "success": 0, "failed": 0}

        for contract in contracts:
            symbol = contract.symbol
            listing_date = contract.listing_date

            kline_cache = self._cache_file("klines", symbol, listing_date, end_date)
            funding_cache = self._cache_file("funding_rates", symbol, listing_date, end_date)
            has_cache = kline_cache.exists() and funding_cache.exists()

            klines = self.get_klines(symbol, listing_date, end_date)
            _ = self.get_funding_rates(symbol, listing_date, end_date)

            if len(klines) > 0:
                if has_cache:
                    stats["cached"] += 1
                else:
                    stats["success"] += 1
            else:
                stats["failed"] += 1

        return stats

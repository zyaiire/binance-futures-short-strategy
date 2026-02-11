from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class ExitReason(Enum):
    TAKE_PROFIT = "止盈"
    STOP_LOSS = "止损"
    TIMEOUT = "超时"
    STILL_OPEN = "持仓中"


@dataclass(frozen=True)
class Contract:
    symbol: str
    listing_date: datetime

    @property
    def listing_date_str(self) -> str:
        return self.listing_date.strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class Position:
    symbol: str
    entry_date: datetime
    entry_price: float
    exit_date: Optional[datetime] = None
    exit_price: Optional[float] = None
    exit_reason: ExitReason = ExitReason.STILL_OPEN
    pnl_pct: float = 0.0
    holding_days: int = 0

    def close(self, exit_date: datetime, exit_price: float, exit_reason: ExitReason) -> None:
        self.exit_date = exit_date
        self.exit_price = exit_price
        self.exit_reason = exit_reason
        self.holding_days = (exit_date - self.entry_date).days
        self.pnl_pct = (self.entry_price - exit_price) / self.entry_price * 100

    def is_closed(self) -> bool:
        return self.exit_reason != ExitReason.STILL_OPEN


@dataclass(frozen=True)
class Signal:
    symbol: str
    price: float
    timestamp: datetime
    funding_rate: float
    price_percentile: float
    days_since_listing: int
    signal_type: str = "ENTRY_SHORT"

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "price": self.price,
            "timestamp": self.timestamp.isoformat(),
            "funding_rate": self.funding_rate,
            "price_percentile": self.price_percentile,
            "days_since_listing": self.days_since_listing,
            "signal_type": self.signal_type,
            "message": f"{self.symbol} 满足做空入场条件",
        }

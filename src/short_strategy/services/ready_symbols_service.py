from datetime import datetime
from typing import Optional

from short_strategy.domain.models import Contract


def split_ready_symbols(contracts: list[Contract], days_after_listing: int, now: Optional[datetime] = None):
    now = now or datetime.now()
    ready, not_ready = [], []

    for contract in contracts:
        days_since = (now - contract.listing_date).days
        record = {
            "symbol": contract.symbol,
            "listing_date": contract.listing_date.strftime("%Y-%m-%d %H:%M:%S"),
            "days_since": days_since,
        }
        if days_since >= days_after_listing:
            ready.append(record)
        else:
            record["days_remaining"] = days_after_listing - days_since
            not_ready.append(record)

    ready.sort(key=lambda x: x["days_since"], reverse=True)
    not_ready.sort(key=lambda x: x["days_remaining"])
    return ready, not_ready

from datetime import datetime, timedelta

import pandas as pd

from short_strategy.domain.config import BacktestConfig
from short_strategy.strategy.entry_rule import evaluate_entry_signal


def test_entry_rule_matches_all_conditions():
    now = datetime(2025, 1, 10)
    listing_date = now - timedelta(days=5)
    config = BacktestConfig(DAYS_AFTER_LISTING=3, LOOKBACK_DAYS=3, PRICE_PERCENTILE=95.0, MIN_FUNDING_RATE=0.0)

    klines = pd.DataFrame(
        {
            "timestamp": [now - timedelta(days=2), now - timedelta(days=1), now],
            "high": [10.0, 12.0, 13.0],
            "close": [11.0, 12.0, 13.0],
        }
    )
    funding = pd.DataFrame({"fundingTime": [now - timedelta(hours=1)], "fundingRate": [0.2]})

    signal = evaluate_entry_signal("TESTUSDT", listing_date, klines, funding, config, now=now)

    assert signal is not None
    assert signal.symbol == "TESTUSDT"


def test_entry_rule_rejects_negative_funding_rate():
    now = datetime(2025, 1, 10)
    listing_date = now - timedelta(days=5)
    config = BacktestConfig(MIN_FUNDING_RATE=0.0)

    klines = pd.DataFrame(
        {
            "timestamp": [now - timedelta(days=2), now - timedelta(days=1), now],
            "high": [10.0, 11.0, 12.0],
            "close": [11.0, 11.5, 12.0],
        }
    )
    funding = pd.DataFrame({"fundingTime": [now - timedelta(hours=1)], "fundingRate": [-0.1]})

    signal = evaluate_entry_signal("TESTUSDT", listing_date, klines, funding, config, now=now)
    assert signal is None

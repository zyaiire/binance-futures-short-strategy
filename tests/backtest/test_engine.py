from datetime import datetime, timedelta

import pandas as pd

from short_strategy.backtest.engine import BacktestEngine
from short_strategy.domain.config import BacktestConfig


def test_engine_simulate_symbol_generates_closed_position() -> None:
    now = datetime(2025, 1, 10)
    listing_date = now - timedelta(days=10)

    config = BacktestConfig(
        DAYS_AFTER_LISTING=3,
        LOOKBACK_DAYS=3,
        PRICE_PERCENTILE=90.0,
        MIN_FUNDING_RATE=0.0,
        TAKE_PROFIT_PCT=10.0,
        STOP_LOSS_PCT=10.0,
        MAX_HOLDING_DAYS=30,
    )
    engine = BacktestEngine(config=config)

    timestamps = [
        now - timedelta(days=4),
        now - timedelta(days=3),
        now - timedelta(days=2),
        now - timedelta(days=1),
    ]
    klines = pd.DataFrame(
        {
            "timestamp": timestamps,
            "high": [100.0, 101.0, 103.0, 104.0],
            "close": [100.0, 101.0, 103.0, 90.0],
        }
    )
    funding = pd.DataFrame(
        {
            "fundingTime": [now - timedelta(days=3), now - timedelta(days=2), now - timedelta(days=1)],
            "fundingRate": [0.2, 0.2, 0.2],
        }
    )

    positions = engine.simulate_symbol("TESTUSDT", listing_date, klines, funding)

    assert len(positions) >= 1
    assert positions[0].is_closed()

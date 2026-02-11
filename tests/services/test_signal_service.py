from datetime import datetime

from short_strategy.services.history_store import SignalHistoryStore


def test_signal_history_store_detects_duplicate(tmp_path):
    store = SignalHistoryStore(tmp_path / "history.json")
    signal = {
        "symbol": "TESTUSDT",
        "timestamp": datetime(2025, 1, 1).isoformat(),
        "price": 100.0,
        "funding_rate": 0.1,
        "days_since_listing": 5,
    }

    assert store.is_new_signal(signal)
    store.record(signal)
    assert not store.is_new_signal(signal)

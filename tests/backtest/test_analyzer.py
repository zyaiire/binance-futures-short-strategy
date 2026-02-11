from datetime import datetime, timedelta

import pandas as pd

from short_strategy.backtest.analyzer import BacktestAnalyzer
from short_strategy.domain.models import ExitReason, Position


def test_analyzer_calculates_metrics_and_exports(tmp_path) -> None:
    entry_time = datetime(2025, 1, 1)

    p1 = Position(symbol="AAAUSDT", entry_date=entry_time, entry_price=100.0)
    p1.close(entry_time + timedelta(days=2), 90.0, ExitReason.TAKE_PROFIT)

    p2 = Position(symbol="BBBUSDT", entry_date=entry_time, entry_price=100.0)
    p2.close(entry_time + timedelta(days=1), 110.0, ExitReason.STOP_LOSS)

    metrics = BacktestAnalyzer.calculate_metrics([p1, p2])

    assert metrics["total_trades"] == 2
    assert metrics["win_rate"] == 50.0
    assert metrics["exit_stats"][ExitReason.TAKE_PROFIT.value]["count"] == 1

    output_path = tmp_path / "positions.csv"
    exported = BacktestAnalyzer.export_positions([p1, p2], output_path=str(output_path))

    assert exported == output_path
    df = pd.read_csv(output_path)
    assert len(df) == 2
    assert set(df["symbol"].tolist()) == {"AAAUSDT", "BBBUSDT"}

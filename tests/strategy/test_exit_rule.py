from datetime import datetime, timedelta

from short_strategy.domain.config import BacktestConfig
from short_strategy.domain.models import ExitReason, Position
from short_strategy.strategy.exit_rule import evaluate_exit_reason


def test_exit_rule_take_profit_first():
    config = BacktestConfig(TAKE_PROFIT_PCT=10.0, STOP_LOSS_PCT=5.0, MAX_HOLDING_DAYS=30)
    entry = datetime(2025, 1, 1)
    position = Position(symbol="TEST", entry_date=entry, entry_price=100.0)

    reason = evaluate_exit_reason(position, entry + timedelta(days=2), 85.0, config)
    assert reason == ExitReason.TAKE_PROFIT


def test_exit_rule_timeout_when_no_profit_or_loss():
    config = BacktestConfig(TAKE_PROFIT_PCT=30.0, STOP_LOSS_PCT=15.0, MAX_HOLDING_DAYS=3)
    entry = datetime(2025, 1, 1)
    position = Position(symbol="TEST", entry_date=entry, entry_price=100.0)

    reason = evaluate_exit_reason(position, entry + timedelta(days=3), 100.0, config)
    assert reason == ExitReason.TIMEOUT

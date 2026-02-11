from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from short_strategy.domain.config import BacktestConfig
from short_strategy.domain.models import ExitReason, Position


@dataclass(frozen=True)
class ExitContext:
    position: Position
    current_date: datetime
    current_price: float


class ExitRule:
    def __init__(self, config: BacktestConfig):
        self.config = config

    def evaluate(self, ctx: ExitContext) -> Optional[ExitReason]:
        pnl_pct = (ctx.position.entry_price - ctx.current_price) / ctx.position.entry_price * 100
        holding_days = (ctx.current_date - ctx.position.entry_date).days

        if pnl_pct >= self.config.TAKE_PROFIT_PCT:
            return ExitReason.TAKE_PROFIT
        if pnl_pct <= -self.config.STOP_LOSS_PCT:
            return ExitReason.STOP_LOSS
        if holding_days >= self.config.MAX_HOLDING_DAYS:
            return ExitReason.TIMEOUT
        return None


def evaluate_exit_reason(
    position: Position,
    current_date: datetime,
    current_price: float,
    config: BacktestConfig,
) -> Optional[ExitReason]:
    return ExitRule(config).evaluate(
        ExitContext(position=position, current_date=current_date, current_price=current_price)
    )

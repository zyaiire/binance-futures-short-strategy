from dataclasses import dataclass
from typing import Any

from short_strategy.domain.models import Position


@dataclass(frozen=True)
class BacktestReport:
    positions: list[Position]
    metrics: dict[str, Any]

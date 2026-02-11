#!/usr/bin/env python3
"""CLI wrapper + compatibility exports for backtest flows."""

import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from short_strategy.cli.backtest import main  # noqa: E402
from short_strategy.domain.config import DEFAULT_CONFIG, BacktestConfig  # noqa: E402
from short_strategy.services.backtest_service import BacktestService  # noqa: E402


def _service(config: BacktestConfig = DEFAULT_CONFIG) -> BacktestService:
    return BacktestService(config=config)


def load_contracts(year: Optional[int] = None):
    contracts = _service().load_contracts(year)
    return [
        {
            "symbol": c.symbol,
            "listing_date": c.listing_date,
            "listing_date_str": c.listing_date.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for c in contracts
    ]


def load_cached_data(symbol: str, listing_date: datetime):
    return _service().load_cached_data(symbol, listing_date)


def backtest_symbol(symbol: str, listing_date: datetime, klines, funding_rates, config: BacktestConfig):
    return _service(config=config).backtest_symbol(symbol, listing_date, klines, funding_rates)


def analyze_results(positions):
    report = BacktestService.calculate_metrics(positions)
    print("=" * 80)
    print("回测结果报告")
    print("=" * 80)
    print(f"总交易次数: {report['total_trades']}")
    print(f"胜率: {report['win_rate']:.2f}%")
    print(f"平均盈亏: {report['avg_pnl']:.2f}%")
    print(f"总盈亏: {report['total_pnl']:.2f}%")
    print(f"盈亏比: {report['profit_factor']:.2f}")
    print(f"平均持仓天数: {report['avg_holding_days']:.1f}天")


if __name__ == "__main__":
    main()

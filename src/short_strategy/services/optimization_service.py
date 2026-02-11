from itertools import product
from typing import Optional

import numpy as np
import pandas as pd

from short_strategy.domain.config import BacktestConfig, DEFAULT_CONFIG
from short_strategy.domain.models import Position
from short_strategy.services.backtest_service import BacktestService


class OptimizationService:
    def __init__(self, backtest_service: Optional[BacktestService] = None) -> None:
        self.backtest_service = backtest_service or BacktestService(config=DEFAULT_CONFIG)

    @staticmethod
    def _calculate_metrics(positions: list[Position]) -> dict:
        closed_positions = [p for p in positions if p.is_closed()]
        if not closed_positions:
            return {
                "total_trades": 0,
                "win_rate": 0,
                "avg_pnl": 0,
                "total_pnl": 0,
                "profit_factor": 0,
                "sharpe_ratio": 0,
                "avg_win": 0,
                "avg_loss": 0,
            }

        returns = [p.pnl_pct for p in closed_positions]
        winning = [p.pnl_pct for p in closed_positions if p.pnl_pct > 0]
        losing = [p.pnl_pct for p in closed_positions if p.pnl_pct <= 0]

        total_trades = len(closed_positions)
        win_rate = len(winning) / total_trades * 100
        avg_pnl = sum(returns) / total_trades
        total_pnl = sum(returns)
        avg_win = sum(winning) / len(winning) if winning else 0
        avg_loss = sum(losing) / len(losing) if losing else 0
        profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else 0
        sharpe_ratio = avg_pnl / np.std(returns) if len(returns) >= 2 and np.std(returns) != 0 else 0

        return {
            "total_trades": total_trades,
            "win_rate": round(win_rate, 2),
            "avg_pnl": round(avg_pnl, 2),
            "total_pnl": round(total_pnl, 2),
            "profit_factor": round(profit_factor, 2),
            "sharpe_ratio": round(sharpe_ratio, 4),
            "avg_win": round(avg_win, 2),
            "avg_loss": round(avg_loss, 2),
        }

    def run(
        self,
        param_grid: dict,
        fixed_params: Optional[dict] = None,
        base_config: BacktestConfig = DEFAULT_CONFIG,
    ) -> pd.DataFrame:
        fixed_params = fixed_params or {}

        contracts = self.backtest_service.load_contracts()
        param_names = list(param_grid.keys())
        param_values = [param_grid[key] for key in param_names]
        combinations = list(product(*param_values))

        rows = []
        for values in combinations:
            params = dict(zip(param_names, values))
            params.update(fixed_params)

            config_data = base_config.model_dump()
            config_data.update(params)
            config = BacktestConfig(**config_data)

            scoped_service = BacktestService(
                config=config,
                contracts_repo=self.backtest_service.contracts_repo,
                data_fetcher=self.backtest_service.data_fetcher,
            )

            positions: list[Position] = []
            for contract in contracts:
                klines, funding_rates = scoped_service.load_cached_data(contract.symbol, contract.listing_date)
                if klines is None:
                    continue
                funding_rates_df = funding_rates if funding_rates is not None else pd.DataFrame()
                positions.extend(
                    scoped_service.backtest_symbol(contract.symbol, contract.listing_date, klines, funding_rates_df)
                )

            metrics = self._calculate_metrics(positions)
            rows.append({**params, **metrics})

        return pd.DataFrame(rows)

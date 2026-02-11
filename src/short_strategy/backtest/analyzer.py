from pathlib import Path
from typing import Any

import pandas as pd

from short_strategy.domain.models import Position


class BacktestAnalyzer:
    """Aggregate backtest metrics and export closed trades."""

    @staticmethod
    def calculate_metrics(positions: list[Position]) -> dict[str, Any]:
        closed_positions = [p for p in positions if p.is_closed()]
        if not closed_positions:
            return {
                "total_trades": 0,
                "win_rate": 0.0,
                "avg_pnl": 0.0,
                "total_pnl": 0.0,
                "profit_factor": 0.0,
                "avg_holding_days": 0.0,
                "exit_stats": {},
                "symbol_stats": {},
            }

        total_trades = len(closed_positions)
        winning = [p for p in closed_positions if p.pnl_pct > 0]
        losing = [p for p in closed_positions if p.pnl_pct <= 0]

        win_rate = len(winning) / total_trades * 100
        avg_pnl = sum(p.pnl_pct for p in closed_positions) / total_trades
        total_pnl = sum(p.pnl_pct for p in closed_positions)
        avg_win = sum(p.pnl_pct for p in winning) / len(winning) if winning else 0
        avg_loss = sum(p.pnl_pct for p in losing) / len(losing) if losing else 0
        profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else 0
        avg_holding_days = sum(p.holding_days for p in closed_positions) / total_trades

        exit_counts: dict[str, int] = {}
        exit_total_pnl: dict[str, float] = {}
        exit_total_days: dict[str, int] = {}

        symbol_trades: dict[str, int] = {}
        symbol_wins: dict[str, int] = {}
        symbol_total_pnl: dict[str, float] = {}

        for p in closed_positions:
            exit_key = p.exit_reason.value
            exit_counts[exit_key] = exit_counts.get(exit_key, 0) + 1
            exit_total_pnl[exit_key] = exit_total_pnl.get(exit_key, 0.0) + p.pnl_pct
            exit_total_days[exit_key] = exit_total_days.get(exit_key, 0) + p.holding_days

            symbol_trades[p.symbol] = symbol_trades.get(p.symbol, 0) + 1
            symbol_total_pnl[p.symbol] = symbol_total_pnl.get(p.symbol, 0.0) + p.pnl_pct
            if p.pnl_pct > 0:
                symbol_wins[p.symbol] = symbol_wins.get(p.symbol, 0) + 1

        exit_summary: dict[str, dict[str, float | int]] = {}
        for key, count in exit_counts.items():
            total_pnl_for_key = exit_total_pnl[key]
            total_days_for_key = exit_total_days[key]
            exit_summary[key] = {
                "count": count,
                "total_pnl": total_pnl_for_key,
                "avg_pnl": total_pnl_for_key / count,
                "avg_holding_days": total_days_for_key / count,
            }

        symbol_summary: dict[str, dict[str, float | int]] = {}
        for symbol, trades in symbol_trades.items():
            wins = symbol_wins.get(symbol, 0)
            total_pnl_for_symbol = symbol_total_pnl[symbol]
            symbol_summary[symbol] = {
                "trades": trades,
                "win_rate": (wins / trades * 100) if trades else 0,
                "total_pnl": total_pnl_for_symbol,
                "avg_pnl": (total_pnl_for_symbol / trades) if trades else 0,
            }

        return {
            "total_trades": total_trades,
            "win_rate": win_rate,
            "avg_pnl": avg_pnl,
            "total_pnl": total_pnl,
            "profit_factor": profit_factor,
            "avg_holding_days": avg_holding_days,
            "exit_stats": exit_summary,
            "symbol_stats": symbol_summary,
        }

    @staticmethod
    def export_positions(positions: list[Position], output_path: str = "full_backtest_results.csv") -> Path:
        closed_positions = [p for p in positions if p.is_closed()]
        records = []
        for p in closed_positions:
            records.append(
                {
                    "symbol": p.symbol,
                    "entry_date": p.entry_date.strftime("%Y-%m-%d"),
                    "entry_price": p.entry_price,
                    "exit_date": p.exit_date.strftime("%Y-%m-%d") if p.exit_date else "",
                    "exit_price": p.exit_price,
                    "exit_reason": p.exit_reason.value,
                    "pnl_pct": round(p.pnl_pct, 2),
                    "holding_days": p.holding_days,
                }
            )

        df = pd.DataFrame(records)
        target = Path(output_path)
        df.to_csv(target, index=False, encoding="utf-8-sig")
        return target

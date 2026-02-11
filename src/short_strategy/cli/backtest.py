import argparse

from short_strategy.domain.config import DEFAULT_CONFIG
from short_strategy.infra.logging import logger, setup_logging
from short_strategy.services.backtest_service import BacktestService


def _print_report(report) -> None:
    metrics = report.metrics
    logger.info("回测结果报告")
    logger.info("总交易次数: {}", metrics["total_trades"])
    logger.info("胜率: {:.2f}%", metrics["win_rate"])
    logger.info("平均盈亏: {:.2f}%", metrics["avg_pnl"])
    logger.info("总盈亏: {:.2f}%", metrics["total_pnl"])
    logger.info("盈亏比: {:.2f}", metrics["profit_factor"])
    logger.info("平均持仓天数: {:.1f}天", metrics["avg_holding_days"])



def main() -> None:
    setup_logging()

    parser = argparse.ArgumentParser(description="运行完整回测")
    parser.add_argument("--year", type=int, default=None, help="合约年份")
    parser.add_argument(
        "--output",
        type=str,
        default="full_backtest_results.csv",
        help="交易记录导出路径",
    )
    args = parser.parse_args()

    service = BacktestService(config=DEFAULT_CONFIG)
    report = service.run(year=args.year)

    _print_report(report)
    output_path = service.export_positions(report.positions, output_path=args.output)
    logger.info("交易记录已导出到: {}", output_path)


if __name__ == "__main__":
    main()

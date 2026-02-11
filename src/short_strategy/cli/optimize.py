import argparse

from short_strategy.domain.config import DEFAULT_CONFIG
from short_strategy.infra.logging import logger, setup_logging
from short_strategy.services.backtest_service import BacktestService
from short_strategy.services.optimization_service import OptimizationService


def main() -> None:
    setup_logging()

    parser = argparse.ArgumentParser(description="参数优化")
    parser.add_argument("--output", type=str, default="optimization_results.csv", help="输出CSV路径")
    args = parser.parse_args()

    param_grid = {
        "DAYS_AFTER_LISTING": [15, 20, 25],
        "PRICE_PERCENTILE": [88.0, 90.0, 92.0, 95.0],
        "TAKE_PROFIT_PCT": [15.0, 18.0, 20.0, 22.0],
        "STOP_LOSS_PCT": [7.0, 8.0, 9.0, 10.0],
        "MAX_HOLDING_DAYS": [20, 25, 30],
    }
    fixed_params = {"LOOKBACK_DAYS": 20, "MIN_FUNDING_RATE": 0.0}

    service = OptimizationService(backtest_service=BacktestService(config=DEFAULT_CONFIG))
    df = service.run(param_grid=param_grid, fixed_params=fixed_params, base_config=DEFAULT_CONFIG)
    df.to_csv(args.output, index=False, encoding="utf-8-sig")

    logger.info("完整结果已导出到: {}", args.output)
    if not df.empty:
        best = df.loc[df["sharpe_ratio"].idxmax()]
        logger.info("推荐的最优参数（基于夏普比率）")
        logger.info("\n{}", best.to_string())


if __name__ == "__main__":
    main()

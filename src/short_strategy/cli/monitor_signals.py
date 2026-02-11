import argparse

from short_strategy.domain.config import DEFAULT_CONFIG
from short_strategy.infra.logging import logger, setup_logging
from short_strategy.services.monitor_service import SignalMonitor


def main() -> None:
    setup_logging()

    parser = argparse.ArgumentParser(description="币安期货做空信号监控器")
    parser.add_argument("--interval", type=int, default=60, help="检测间隔（分钟）")
    parser.add_argument("--once", action="store_true", help="只运行一次检测")
    parser.add_argument("--verbose", action="store_true", help="显示详细信息")
    args = parser.parse_args()

    monitor = SignalMonitor(config=DEFAULT_CONFIG)

    if args.once:
        logger.info("交易信号检测（单次运行）")
        signals = monitor.run_once(verbose=args.verbose)
        if signals:
            logger.info("检测完成，发现 {} 个新信号", len(signals))
            for signal in signals:
                logger.info("- {}: ${:.4f}", signal["symbol"], signal["price"])
        else:
            logger.info("检测完成，未发现新信号")
    else:
        monitor.run_loop(interval_minutes=args.interval, verbose=args.verbose)


if __name__ == "__main__":
    main()

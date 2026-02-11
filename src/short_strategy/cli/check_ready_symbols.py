import argparse
from datetime import datetime

from short_strategy.data.contracts_repository import ContractsRepository
from short_strategy.domain.config import DEFAULT_CONFIG
from short_strategy.infra.logging import logger, setup_logging
from short_strategy.services.ready_symbols_service import split_ready_symbols


def main() -> None:
    setup_logging()

    parser = argparse.ArgumentParser(description="检查哪些币种已经上线满N天")
    parser.add_argument("--days", type=int, default=None, help="上线后等待天数")
    parser.add_argument("--year", type=int, default=None, help="合约年份")
    args = parser.parse_args()

    days_after_listing = args.days if args.days is not None else DEFAULT_CONFIG.DAYS_AFTER_LISTING
    contracts = ContractsRepository().load(args.year)
    now = datetime.now()
    ready, not_ready = split_ready_symbols(contracts, days_after_listing=days_after_listing, now=now)

    logger.info("币种状态检查（策略要求：上线满{}天）", days_after_listing)
    logger.info("当前时间: {}", now.strftime("%Y-%m-%d %H:%M:%S"))

    logger.info("已满{}天，可检测币种（{}个）", days_after_listing, len(ready))
    if ready:
        for item in ready[:20]:
            logger.info(
                "  {:20s} - 上线于 {} ({}天前)",
                item["symbol"],
                item["listing_date"],
                item["days_since"],
            )
        if len(ready) > 20:
            logger.info("  ... 还有 {} 个币种", len(ready) - 20)
    else:
        logger.info("  暂无")

    logger.info("未满{}天，还需等待的币种（{}个）", days_after_listing, len(not_ready))
    if not_ready:
        for item in not_ready[:10]:
            logger.info(
                "  {:20s} - 上线于 {} (还需等待 {} 天)",
                item["symbol"],
                item["listing_date"],
                item["days_remaining"],
            )
        if len(not_ready) > 10:
            logger.info("  ... 还有 {} 个币种", len(not_ready) - 10)
    else:
        logger.info("  暂无")


if __name__ == "__main__":
    main()

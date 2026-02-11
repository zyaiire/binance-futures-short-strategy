import argparse
from datetime import datetime

from short_strategy.data.contracts_repository import ContractsRepository
from short_strategy.infra.logging import logger, setup_logging


def main() -> None:
    setup_logging()

    parser = argparse.ArgumentParser(description="获取币安今年上线的合约币种")
    parser.add_argument("--year", type=int, default=datetime.now().year, help="目标年份")
    args = parser.parse_args()

    repo = ContractsRepository()
    logger.info("正在获取 {} 年上线的合约...", args.year)
    contracts = repo.refresh_from_exchange(year=args.year)

    logger.info("{} 年上线的合约币种（共 {} 个）", args.year, len(contracts))
    for idx, contract in enumerate(contracts, start=1):
        logger.info("{:3d}. {:20s} - 上线时间: {}", idx, contract.symbol, contract.listing_date_str)

    logger.info("结果已保存到: binance_new_contracts_{}.json", args.year)
    logger.info("结果已保存到: binance_new_contracts_{}.csv", args.year)


if __name__ == "__main__":
    main()

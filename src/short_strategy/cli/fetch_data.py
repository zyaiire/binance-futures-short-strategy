import argparse
from datetime import datetime

from short_strategy.data.contracts_repository import ContractsRepository
from short_strategy.data.market_data_repository import DataFetcher
from short_strategy.infra.logging import logger, setup_logging


def main() -> None:
    setup_logging()

    parser = argparse.ArgumentParser(description="批量下载K线与资金费率并缓存")
    parser.add_argument("--year", type=int, default=None, help="合约年份，不传则自动解析")
    args = parser.parse_args()

    contracts = ContractsRepository().load(args.year)
    fetcher = DataFetcher()

    logger.info("数据获取 - {} 个币种", len(contracts))

    stats = fetcher.fetch_all_contracts_data(contracts, end_date=datetime.now())

    logger.info("数据获取完成")
    logger.info("已有缓存: {} 个", stats["cached"])
    logger.info("新获取成功: {} 个", stats["success"])
    logger.info("失败: {} 个", stats["failed"])
    logger.info("总计可用: {} 个", stats["cached"] + stats["success"])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""CLI wrapper + compatibility export for DataFetcher."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from short_strategy.cli.fetch_data import main  # noqa: E402
from short_strategy.data.market_data_repository import DataFetcher  # noqa: E402

__all__ = ["DataFetcher"]


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""CLI wrapper: check ready symbols."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from short_strategy.cli.check_ready_symbols import main  # noqa: E402


if __name__ == "__main__":
    main()

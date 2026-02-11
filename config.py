#!/usr/bin/env python3
"""Compatibility exports for strategy configuration."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from short_strategy.domain.config import (  # noqa: E402
    AGGRESSIVE_CONFIG,
    CONSERVATIVE_CONFIG,
    DEFAULT_CONFIG,
    OPTIMIZATION_GRID,
    BacktestConfig,
)

__all__ = [
    "BacktestConfig",
    "DEFAULT_CONFIG",
    "OPTIMIZATION_GRID",
    "CONSERVATIVE_CONFIG",
    "AGGRESSIVE_CONFIG",
]

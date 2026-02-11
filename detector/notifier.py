#!/usr/bin/env python3
"""Compatibility wrapper for macOS notifier."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from short_strategy.infra.notifier import MacOSNotifier  # noqa: E402

__all__ = ["MacOSNotifier"]

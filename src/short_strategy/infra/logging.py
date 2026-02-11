import sys
from pathlib import Path

from loguru import logger

from short_strategy.config.settings import AppSettings, get_settings


def setup_logging(settings: AppSettings | None = None) -> None:
    """Configure loguru once per process with console + optional file sink."""
    app_settings = settings or get_settings()
    log_settings = app_settings.logging

    logger.remove()
    logger.add(sys.stderr, level=log_settings.level, format=log_settings.format)

    if log_settings.enable_file and log_settings.file:
        file_path = Path(log_settings.file)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        logger.add(
            file_path,
            level=log_settings.level,
            format=log_settings.format,
            rotation=log_settings.rotation,
            retention=log_settings.retention,
        )


__all__ = ["setup_logging", "logger"]

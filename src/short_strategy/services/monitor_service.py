import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from short_strategy.domain.config import BacktestConfig, DEFAULT_CONFIG
from short_strategy.infra.logging import logger
from short_strategy.infra.notifier import MacOSNotifier
from short_strategy.services.history_store import SignalHistoryStore
from short_strategy.services.signal_service import SignalService


class SignalMonitor:
    def __init__(
        self,
        config: BacktestConfig = DEFAULT_CONFIG,
        history_file: Optional[str] = None,
        signal_service: Optional[SignalService] = None,
    ) -> None:
        self.config = config
        self.signal_service = signal_service or SignalService(config=config)
        default_history = Path("detector") / "signal_history.json"
        self.store = SignalHistoryStore(history_file or default_history)

    def run_once(self, verbose: bool = False) -> list[dict]:
        if verbose:
            logger.info("开始扫描交易信号")

        all_signals = [s.to_dict() for s in self.signal_service.scan()]
        new_signals = [signal for signal in all_signals if self.store.is_new_signal(signal)]

        if verbose:
            logger.info("检测到 {} 个信号，其中 {} 个为新信号", len(all_signals), len(new_signals))

        for signal in new_signals:
            success = MacOSNotifier.send_trading_signal(
                symbol=signal["symbol"],
                price=signal["price"],
                funding_rate=signal["funding_rate"],
                days_since_listing=signal["days_since_listing"],
            )
            if verbose:
                logger.info(
                    "{} {}: ${:.4f} (费率: {:.4f}%, 上线{}天)",
                    "✓" if success else "✗",
                    signal["symbol"],
                    signal["price"],
                    signal["funding_rate"],
                    signal["days_since_listing"],
                )
            self.store.record(signal)

        return new_signals

    def run_loop(self, interval_minutes: int = 60, verbose: bool = False) -> None:
        logger.info("交易信号监控器启动")
        logger.info("检测间隔: {} 分钟", interval_minutes)
        logger.info("历史记录文件: {}", self.store.history_file)

        try:
            while True:
                new_signals = self.run_once(verbose=verbose)
                if new_signals:
                    logger.info("检测到 {} 个新信号，已发送通知", len(new_signals))
                elif verbose:
                    logger.info("未检测到新信号")

                logger.info("等待 {} 分钟后再次检测", interval_minutes)
                time.sleep(interval_minutes * 60)
        except KeyboardInterrupt:
            logger.info("收到停止信号，监控器已停止")

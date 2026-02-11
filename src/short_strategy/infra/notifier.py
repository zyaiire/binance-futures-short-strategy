import subprocess


class MacOSNotifier:
    @staticmethod
    def send_notification(title: str, message: str, subtitle: str = "") -> bool:
        script = f'display notification "{message}" with title "{title}" subtitle "{subtitle}"'
        try:
            subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
            return True
        except Exception:
            return False

    @staticmethod
    def send_trading_signal(symbol: str, price: float, funding_rate: float, days_since_listing: int) -> bool:
        return MacOSNotifier.send_notification(
            title="交易信号提醒",
            subtitle=f"{symbol} - 做空信号",
            message=(
                f"价格: ${price:.4f}\\n"
                f"资金费率: {funding_rate:.4f}%\\n"
                f"上线天数: {days_since_listing} 天\\n"
                "建议操作: 做空"
            ),
        )

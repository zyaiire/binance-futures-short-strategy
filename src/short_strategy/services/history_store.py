import json
from pathlib import Path
from typing import Union


class SignalHistoryStore:
    def __init__(self, history_file: Union[str, Path]) -> None:
        self.history_file = Path(history_file)
        self.history = self._load()

    def _load(self) -> dict:
        if not self.history_file.exists():
            return {}
        try:
            return json.loads(self.history_file.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def save(self) -> None:
        self.history_file.write_text(
            json.dumps(self.history, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def is_new_signal(self, signal: dict, price_change_threshold: float = 5.0) -> bool:
        symbol = signal["symbol"]
        if symbol not in self.history:
            return True

        old_price = self.history[symbol].get("price", 0)
        new_price = signal["price"]

        if old_price <= 0:
            return True

        change_pct = abs((new_price - old_price) / old_price * 100)
        return change_pct >= price_change_threshold

    def record(self, signal: dict) -> None:
        self.history[signal["symbol"]] = {
            "timestamp": signal["timestamp"],
            "price": signal["price"],
            "funding_rate": signal["funding_rate"],
            "days_since_listing": signal["days_since_listing"],
            "notified": True,
        }
        self.save()

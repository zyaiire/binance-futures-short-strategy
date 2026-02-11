import json
from datetime import datetime

from short_strategy.data.contracts_repository import ContractsRepository
from short_strategy.domain.models import Contract


def test_contracts_repository_roundtrip(tmp_path):
    repo = ContractsRepository(root_dir=tmp_path)
    contracts = [
        Contract(symbol="AAAUSDT", listing_date=datetime(2025, 1, 2, 10, 0, 0)),
        Contract(symbol="BBBUSDT", listing_date=datetime(2025, 1, 1, 10, 0, 0)),
    ]

    repo.save(contracts, year=2025)
    loaded = repo.load(year=2025)

    assert [c.symbol for c in loaded] == ["BBBUSDT", "AAAUSDT"]

    payload = json.loads((tmp_path / "binance_new_contracts_2025.json").read_text(encoding="utf-8"))
    assert payload[0]["symbol"] == "BBBUSDT"

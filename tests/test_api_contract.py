from pathlib import Path

import yaml


def test_openapi_contract_loads() -> None:
    path = Path(__file__).resolve().parents[2] / "specs" / "001-cfa-registration-exercise" / "contracts" / "openapi.yaml"
    assert yaml.safe_load(path.resolve().read_text(encoding="utf-8"))["openapi"] == "3.1.0"

from pathlib import Path
import sys

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from synergy.contracts import DataContract


@pytest.fixture
def contract() -> DataContract:
    return DataContract.from_json(ROOT / "configs/data_contract.json")


def toy_frame() -> pd.DataFrame:
    return pd.DataFrame({
        "record_id": ["toy-1"], "drug_a_id": ["A"], "drug_b_id": ["B"],
        "cell_line_id": ["C"], "target": [0.5], "feature_1": [1.0], "feature_2": [2.0],
    })


def test_returns_features_in_contract_order(contract: DataContract) -> None:
    result = contract.validate(toy_frame())
    assert list(result.columns) == list(contract.features)


def test_missing_identifier_is_rejected(contract: DataContract) -> None:
    with pytest.raises(ValueError, match="Missing required"):
        contract.validate(toy_frame().drop(columns="drug_a_id"))


def test_non_numeric_feature_is_rejected(contract: DataContract) -> None:
    frame = toy_frame()
    frame["feature_1"] = "not numeric"
    with pytest.raises(TypeError, match="must be numeric"):
        contract.validate(frame)

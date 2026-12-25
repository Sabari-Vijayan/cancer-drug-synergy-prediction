"""Exercise the data contract with synthetic rows; does not load project data."""

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from synergy.contracts import DataContract  # noqa: E402


def main() -> None:
    contract = DataContract.from_json(ROOT / "configs/data_contract.json")
    example = pd.DataFrame(
        [
            {"record_id": "toy-001", "drug_a_id": "drug-A", "drug_b_id": "drug-B", "cell_line_id": "cell-X", "target": 0.42, "feature_1": 1.2, "feature_2": 3.4},
            {"record_id": "toy-002", "drug_a_id": "drug-C", "drug_b_id": "drug-D", "cell_line_id": "cell-Y", "target": -0.15, "feature_1": 0.8, "feature_2": 2.1},
        ]
    )
    model_inputs = contract.validate(example)
    output = ROOT / "artifacts" / "contract_example.parquet"
    output.parent.mkdir(parents=True, exist_ok=True)
    example.to_parquet(output, index=False)
    print(f"Validated {len(model_inputs)} synthetic rows ({', '.join(model_inputs.columns)}).")
    print(f"Wrote synthetic contract example to {output.relative_to(ROOT)}")
    if contract.status == "provisional":
        print("Reminder: schema is provisional; confirm it before using real data.")


if __name__ == "__main__":
    main()

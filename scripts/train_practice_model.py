"""Train a small UniSyn/DrugComb ZIP-score practice model.

This is for learning the ML pipeline only. It is not the team's final
evaluation protocol or a clinically useful predictor.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
import xgboost
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBRegressor


REPO_ROOT = Path(__file__).resolve().parents[1]
REQUIRED_COLUMNS = [
    "drug_row",
    "drug_col",
    "cell_line_name",
    "synergy_zip",
]
FEATURE_COLUMNS = ["drug_1", "drug_2", "cell_line_name"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data",
        type=Path,
        default=REPO_ROOT / "data" / "drugcomb_after_clean.csv",
        help="Path to drugcomb_after_clean.csv (default: data/ in this repo)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "artifacts" / "uni_syn_practice_model.joblib",
        help="Where to save the trained pipeline",
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=10_000,
        help="Maximum random rows to use (default: 10000)",
    )
    args = parser.parse_args()

    if args.rows < 2:
        parser.error("--rows must be at least 2")
    if not args.data.is_file():
        parser.error(
            f"Dataset not found: {args.data}\n"
            "Download/copy drugcomb_after_clean.csv locally; it is not "
            "included in this repository."
        )

    data = pd.read_csv(args.data, usecols=REQUIRED_COLUMNS)
    data = data.dropna(subset=REQUIRED_COLUMNS)
    if len(data) < 2:
        parser.error("Need at least two valid rows after dropping missing values.")

    # Use a reproducible random subset so the practice run stays small.
    data = data.sample(n=min(args.rows, len(data)), random_state=42)

    # Sort the pair so drug A + drug B has the same representation as B + A.
    pair = data[["drug_row", "drug_col"]].astype(str)
    data["drug_1"] = pair.min(axis=1)
    data["drug_2"] = pair.max(axis=1)

    X = data[FEATURE_COLUMNS]
    y = pd.to_numeric(data["synergy_zip"], errors="coerce")
    valid = y.notna()
    X, y = X.loc[valid], y.loc[valid]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    encode_names = ColumnTransformer(
        [
            (
                "names",
                OneHotEncoder(handle_unknown="ignore"),
                FEATURE_COLUMNS,
            )
        ]
    )
    model = make_pipeline(
        encode_names,
        XGBRegressor(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.1,
            objective="reg:squarederror",
            n_jobs=4,
            random_state=42,
        ),
    )

    print(f"Rows selected: {len(X):,}")
    print(f"Training rows: {len(X_train):,}")
    print(f"Test rows:     {len(X_test):,}")
    print("Target:        synergy_zip")
    print(f"Inputs:        {', '.join(FEATURE_COLUMNS)}")
    print("Training XGBoost...")
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    model_mae = mean_absolute_error(y_test, predictions)
    model_rmse = float(np.sqrt(mean_squared_error(y_test, predictions)))
    mean_prediction = np.full(len(y_test), y_train.mean())
    baseline_mae = mean_absolute_error(y_test, mean_prediction)
    baseline_rmse = float(np.sqrt(mean_squared_error(y_test, mean_prediction)))

    print(f"Model MAE:      {model_mae:.3f}")
    print(f"Model RMSE:     {model_rmse:.3f}")
    print(f"Mean baseline MAE:  {baseline_mae:.3f}")
    print(f"Mean baseline RMSE: {baseline_rmse:.3f}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, args.output)
    print(f"Saved pipeline: {args.output}")

    # Save enough run context to interpret this practice result later.
    metadata = {
        "purpose": "practice pipeline only; not final project evaluation",
        "source_file": args.data.name,
        "rows_sampled": int(len(X)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "target": "synergy_zip",
        "features": FEATURE_COLUMNS,
        "split": "random row split; test_size=0.2; random_state=42",
        "metrics": {
            "model_mae": float(model_mae),
            "model_rmse": model_rmse,
            "mean_baseline_mae": float(baseline_mae),
            "mean_baseline_rmse": baseline_rmse,
        },
        "versions": {
            "python_note": "Use the same compatible environment to reload joblib.",
            "scikit_learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
        },
        "model_output": args.output.name,
    }
    metadata_path = args.output.with_suffix(".metrics.json")
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"Saved run details: {metadata_path}")


if __name__ == "__main__":
    main()

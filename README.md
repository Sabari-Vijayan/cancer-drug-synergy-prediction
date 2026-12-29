# Explainable drug synergy prediction

Research project scaffold for predicting drug-combination synergy with XGBoost and explaining model outputs with SHAP. This repository is for computational research, not clinical treatment advice.

## Quick start

Use Python 3.10 or newer. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/contract_smoke_test.py
```

The smoke test uses synthetic data only and writes `artifacts/contract_example.parquet`. It does not read any dataset. RDKit installation can vary by operating system; if pip cannot install it, use the official conda-forge package and then install the remaining requirements.

## Repository layout

```text
configs/                 Dataset and feature schema configuration
data/                    Local data staging (ignored by Git)
docs/                    Interface and data documentation
features/                Feature-generation modules
models/                  Training and evaluation code
notebooks/               Exploratory notebooks
reports/                 Generated figures and reports (ignored by Git)
scripts/                 Small runnable entry points
src/synergy/             Shared contracts and project code
tests/                   Automated tests
artifacts/               Local model and example outputs (ignored by Git)
```

Existing project files and dataset folders are retained. Do not move, rename, or commit raw data as part of this scaffold.

## Data contract (provisional; confirm with Visakh and Shan)

Each row represents one drug pair measured in one cell line. `configs/data_contract.json` is the canonical editable schema. It names the target and required identifiers and lists the feature columns. The initial configuration uses placeholder target/features because the dataset audit and team agreement have not yet established them. **Replace those placeholders before validating real data or training.**

Required identifiers are `record_id`, `drug_a_id`, `drug_b_id`, and `cell_line_id`. `target` is numeric. Feature columns must be numeric and explicitly listed; identifiers and target are never treated as model features. Preserve source rows and record provenance. Keep all learned transforms (including scaling and feature selection) fit on training data only. Split/group IDs and split policy belong to Shan's evaluation protocol, not an inferred random row split.

Run `python scripts/contract_smoke_test.py` for a synthetic end-to-end contract example. After Visakh provides a frozen feature table and its agreed column list, update the JSON and add data-specific validation/tests. No real dataset is loaded by default.

## Interfaces

- **Data → training:** a feature table with the configured identifier, target, and ordered numeric feature columns. Keep the feature list/version with every model artifact.
- **Training → app/explanations:** a predictor accepts a DataFrame containing those ordered feature columns and returns one numeric prediction per row. Explainability code can request raw input features separately; never let the app silently reorder or invent columns.
- **Reproducibility:** store config, seed, split IDs, environment, metrics, and model version beside each result. Use Shan's approved split/evaluation script once available.

These interfaces are starter agreements, not claims about the dataset. Sabari should circulate them to Visakh, Shan, and Vivek and update them after team confirmation.

## UniSyn practice pilot

A beginner-sized XGBoost practice pipeline and optional local Streamlit UI
are available in [`apps/unisyn_practice/`](apps/unisyn_practice/). The pilot
uses a random sample of the UniSyn DrugComb cleaned table and predicts
`synergy_zip` from drug labels and a cell-line name. It is for learning the
load → encode → train → evaluate → predict workflow only; it is not the final
project model or evaluation protocol.

The dataset and trained model are not committed. Follow the app README to
download the data locally, train the model, and start the UI. Read
[`docs/unisyn_drugcomb_data_guide.txt`](docs/unisyn_drugcomb_data_guide.txt)
for dataset provenance, column explanations, and leakage cautions.

## Useful commands

```bash
pytest
python scripts/contract_smoke_test.py
```

See `docs/data_contract.md` for the field definitions and handoff checklist.

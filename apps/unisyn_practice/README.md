# UniSyn practice predictor

Small learning/demo app for the UniSyn DrugComb table. It predicts the
`synergy_zip` value from two drug labels and a cell-line name using a saved
XGBoost pipeline.

This is not the final team model, final evaluation, or a clinical tool. It
uses a 10,000-row random sample and a random row-level train/test split.

## 1. Get the data locally

Download `drugcomb_after_clean.csv` from the UniSyn Zenodo release and place
it at:

```text
team-repo/data/drugcomb_after_clean.csv
```

The dataset is intentionally not committed to GitHub.

## 2. Install dependencies

From the `team-repo` root, use Python 3.12 and create/activate a virtual
environment, then run:

```bash
python -m pip install -r apps/unisyn_practice/requirements.txt
```

The serialized model should be loaded with compatible scikit-learn and
XGBoost versions. The scikit-learn version is pinned because joblib
serialization is version-sensitive.

## 3. Train the practice model

From the `team-repo` root:

```bash
python scripts/train_practice_model.py
```

By default, this samples up to 10,000 rows, uses an 80/20 random split, and
saves the pipeline and run metrics under the ignored `artifacts/` folder.
The pipeline inputs are `drug_1`, `drug_2`, and `cell_line_name`; the target
is `synergy_zip`. Other score/assay columns are not used as predictors.

Options:

```bash
python scripts/train_practice_model.py --help
python scripts/train_practice_model.py --data /path/to/drugcomb_after_clean.csv --rows 5000
```

## 4. Start the local web app

From the `team-repo` root:

```bash
streamlit run apps/unisyn_practice/app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).
The interface offers drug and cell-line values present in the fitted
encoder. It displays a prediction, not an observed experimental result.

## Data and method background

See [`../../docs/unisyn_drugcomb_data_guide.txt`](../../docs/unisyn_drugcomb_data_guide.txt)
for the table columns, provenance, preprocessing notes, and leakage cautions.
For final work, the team must agree on the target, features, and a suitable
UniSyn unseen-data split; this practice app does not implement that protocol.

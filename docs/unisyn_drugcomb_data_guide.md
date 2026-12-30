# UniSyn DrugComb Cleaned Table: A Beginner’s Guide

## File covered

`datasets/UniZyn/UniSyn-data/Preprocessing/drugcomb_after_clean.csv`

This guide explains the local CSV in plain language. The local folder is named
`UniZyn`, but the dataset and paper spell the name **UniSyn**.

## At a glance

Each row describes a drug pair measured in a cancer cell line, together with
experimental response summaries and several synergy scores. It is not just a
list of drugs: many columns are measurements or scores calculated from
experiments.

The local file contains:

- **451,129 data rows**, plus one header row
- **19 columns**
- No blank CSV cells in the checked local copy

The first column has an empty header and contains values such as `0`, `1`,
`2`, and so on. It is a saved row index—not a biological measurement or useful
model input. Pandas may call it `Unnamed: 0`.

## Provenance

UniSyn is the framework and data package described in:

> Chen et al., “UniSyn: a multi-modal framework with knowledge transfer for
> anti-cancer drug synergy prediction,” *Genome Biology* (2026).
> <https://doi.org/10.1186/s13059-026-03972-9>

Official sources:

- [UniSyn GitHub repository](https://github.com/codejiajia/UniSyn)
- [UniSyn Zenodo release](https://doi.org/10.5281/zenodo.17313540)
- [DrugComb portal](https://drugcomb.org)

The UniSyn README says its curated DrugComb data are derived from DrugComb.
The UniSyn preprocessing notebook for this table loads a DrugComb summary
table named `summary_v_1_5.csv`. This is a processed DrugComb-derived table
distributed with UniSyn, not a new experiment performed for this project.

## Documented preparation steps

The released UniSyn preprocessing notebook documents these main operations:

1. Load the DrugComb summary table.
2. Remove records without both drug names.
3. Check score columns and remove rows where the Loewe score cannot be
   converted to a number.
4. Group repeated measurements by `drug_row`, `drug_col`, and
   `cell_line_name`.
5. Average numeric response and score columns within each group.
6. Keep tissue and drug-target annotations from the first record in each
   group.
7. Add or map cell-line identifiers used by UniSyn/CCLE feature files.
8. Save the prepared table and related feature and split files.

Therefore, a row is generally an **aggregated drug-pair/cell-line record**,
not one individual dose-well measurement. The row count above is for the
current local copy after preparation. See the source notebook for
implementation details and the exact procedure.

UniSyn also distributes separate drug fingerprints, drug sequence and graph
representations, cell-line gene-expression/mutation/copy-number features,
ID/name maps, and prepared unseen-data splits. This CSV alone does not contain
all the multimodal inputs used by the UniSyn research model.

## Column reference

| Column | Meaning and role |
|---|---|
| *(blank header)* | Saved row number/index. Not a feature or outcome. |
| `drug_row` | Name of the first drug in the combination, using the source table’s “row” terminology. |
| `drug_col` | Name of the second drug, using the source table’s “column” terminology. |
| `ModelID` | Cell-line model identifier used to connect the record to cell-line annotations/features (for example, a CCLE/DepMap-style ID). |
| `ic50_row` | IC50-related response value associated with `drug_row`. IC50 is the concentration associated with 50% inhibition in a dose-response analysis. Verify this column’s exact units and derivation in DrugComb documentation. |
| `ic50_col` | IC50-related response value associated with `drug_col`; verify exact units and derivation in DrugComb documentation. |
| `ri_row` | Relative-inhibition/response summary associated with `drug_row`. An experimental response measure, not a drug identity. |
| `ri_col` | Relative-inhibition/response summary associated with `drug_col`. |
| `css_row` | CSS (combination sensitivity score) value associated with `drug_row`/its response side. |
| `css_col` | CSS value associated with `drug_col`/its response side. |
| `css_ri` | CSS-related response summary in the DrugComb source table. Consult the DrugComb data dictionary for its precise calculation and units. |
| `S_sum` | Source-provided S-score summary. It is an experimental response/synergy summary, not a drug feature. Confirm its exact calculation in DrugComb version 1.5 documentation before interpreting it. |
| `S_mean` | Source-provided mean S-score summary. Confirm its calculation and interpretation in DrugComb documentation. |
| `S_max` | Source-provided maximum S-score summary. Confirm its calculation and interpretation in DrugComb documentation. |
| `synergy_zip` | Synergy score under the ZIP (Zero Interaction Potency) reference model. This is the project’s proposed first prediction target. Larger/more positive values generally indicate greater synergy under this model; follow source documentation for interpretation and thresholds. |
| `synergy_loewe` | Synergy score under the Loewe additivity reference model. |
| `synergy_hsa` | Synergy score under the HSA (Highest Single Agent) reference model. |
| `synergy_bliss` | Synergy score under the Bliss independence reference model. |
| `cell_line_name` | Human-readable name of the tested cancer cell line. |

ZIP, Loewe, HSA, and Bliss are different reference models for judging
combination effects. They are related outcomes, but they are not
interchangeable and can disagree. The explanations above describe the column
families, not every formula or unit. DrugComb’s data dictionary and scoring
documentation are authoritative for exact definitions.

## How the columns relate

- `drug_row` + `drug_col` + `cell_line_name` identify the experimental
  context: which drug pair was tested in which cell line.
- `ModelID` connects the readable cell-line name to an identifier and
  potentially to molecular-profile files.
- `ic50_*`, `ri_*`, `css_*`, and `S_*` summarize drug response or combination
  assay results. They are experimental/derived values, not just drug
  descriptors.
- `synergy_zip`, `synergy_loewe`, `synergy_hsa`, and `synergy_bliss` are
  alternative synergy outcomes for the same context. In a prediction task,
  one selected score is the answer (the target).

For example, if the target is `synergy_zip`, the drug names and cell line
describe the input context; `synergy_zip` is the value the model is asked to
estimate.

## Using it for a first model

For the team’s initial practice experiment:

- **Target (answer):** `synergy_zip`
- **Simple starting inputs:** `drug_row`, `drug_col`, `cell_line_name`
- `ModelID` can be used as an alternative cell-line identifier, but it is an
  ID, not a biological measurement.

### Avoid target leakage

When predicting `synergy_zip`, do **not** include these columns as model
inputs:

- `synergy_zip` itself
- `synergy_loewe`, `synergy_hsa`, `synergy_bliss`
- `S_sum`, `S_mean`, `S_max`, `css_ri`, `css_row`, `css_col`
- `ic50_row`, `ic50_col`, `ri_row`, `ri_col`

These contain other outcomes or assay-derived response information. Including
them may let the model indirectly access the experimental answer. That is
data leakage if the intended use is to predict synergy before performing the
combination experiment.

Drug and cell-line names alone are useful for learning the pipeline, but a
model may mostly memorize familiar drugs/cell lines. They do not represent
the full UniSyn multimodal inputs. Later, the team can add precomputed drug
and cell-line molecular features from the matching UniSyn files, after
checking ID mappings and split definitions.

A random train/test split is useful for a quick coding exercise. It answers:

> Can the model predict held-out rows when similar drugs and cell lines may
> also occur in training?

It does **not** answer:

> Can the model predict a drug pair or cell line it has never seen?

For that harder question, use and document an appropriate UniSyn `Unseen`
split (for example, `DrugPairOut`, `CellOut`, or `BothOut`). Do not casually
reshuffle those prepared splits; agree on the split with the team.

The local `sample.csv` contains only 120 rows. It is suitable for checking
that code runs, not for estimating reliable model performance.

## Important cautions

- This is preclinical cell-line/experimental data, not patient data or
  clinical treatment advice.
- A model score is a computational estimate. It does not prove that a drug
  pair works biologically or clinically.
- Drug-pair order is not inherently meaningful. Make pair features
  order-independent (or consistently canonicalize the pair) where
  appropriate.
- A random row split can put related observations in both training and test
  data, making performance look better than true generalization.
- Do not assume a column is a valid predictor just because it is numeric.
- Preserve the original source file. Save derived modeling tables
  separately, and record the code, data version, target, features, and split.
- Confirm data/software license and citation requirements from the specific
  Zenodo record, source datasets, and paper before redistribution.

## Sources and further reading

- [UniSyn paper](https://doi.org/10.1186/s13059-026-03972-9)
- [UniSyn code and preprocessing notebook](https://github.com/codejiajia/UniSyn)
  — see `UniSyn/data_preprocessing/1.dataset_preprocessing.ipynb`
- [UniSyn data release](https://doi.org/10.5281/zenodo.17313540)
- [DrugComb portal](https://drugcomb.org)

Use the paper and repository to understand how UniSyn prepared its files, and
DrugComb’s current data documentation to verify score formulas and units.
This guide records what can be verified from the local CSV and referenced
UniSyn materials; details requiring the DrugComb data dictionary are
explicitly marked rather than guessed.

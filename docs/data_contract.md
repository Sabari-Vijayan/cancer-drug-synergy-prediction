# Provisional data and model contract

This contract is a starting point for the S1 team discussion. It does not claim that the current local datasets have these columns. Visakh owns source-data auditing and feature generation; Shan owns splits and evaluation; Vivek owns the app/explanation integration. Confirm names and meanings together before using real data.

## Row-level table

| Field group | Initial names | Rule |
|---|---|---|
| Row identity | `record_id` | Stable source/derived row key; document how it is created. |
| Pair identity | `drug_a_id`, `drug_b_id` | Stable drug identifiers; pair ordering/canonicalization must be agreed and tested. |
| Context identity | `cell_line_id` | Stable cell-line identifier. |
| Label | `target` | Numeric measured synergy score, with exact source definition and units documented. |
| Predictors | Configured `features` | Numeric, ordered, versioned columns; no identifiers or target included. |

The exact target, identifiers, duplicate policy, missing-value policy, feature names, and source/split columns remain open until the data audit. The editable provisional list lives in `configs/data_contract.json`.

## Model boundary

- Training receives a table and the explicit ordered feature list from the frozen contract.
- Prediction receives a DataFrame with exactly those feature columns and returns a one-dimensional numeric prediction for each input row.
- Contract validation rejects missing required or non-numeric fields and returns predictors in the canonical configured order. App code should separately reject unexpected user-input fields rather than silently accepting them.
- Save the contract version and feature order with the fitted model. Explanations use the same model version and feature names.
- Learned preprocessing is fitted on training data only and reused unchanged on validation/test/demo rows.

## Handoff checklist

- [ ] Visakh confirms source, target definition, identifiers, feature schema, missing/duplicate handling, and provenance.
- [ ] Shan confirms grouping/split identifiers, strict-split strategy, and evaluation interface.
- [ ] Vivek confirms app inputs and the prediction/explanation call shape.
- [ ] Team agrees the feature order/version and records it in configuration.
- [ ] Replace the placeholders and `provisional` status in `configs/data_contract.json` before real-data validation.

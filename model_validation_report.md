# Model Validation Report — Repaired Sugeno v2.0.0

## Summary
- **Rule base:** `81` total rules (`31` empirical with `sum_alpha_train > 0`, `50` calibrated with `sum_alpha_train == 0`).
- **Support breakdown:** `18` solid empirical (`sum_alpha >= 0.5`), `13` low-alpha empirical (`sum_alpha < 0.5`), `50` calibrated.
- **Changed vs v1 (`references/rule_base_81.csv`):** `30` rules updated.
- **R35 audit:** `sum_alpha_train = 0.285714`, `z_i = 74.000000`, activating train rows: `S17(0.285714)`.

## Evaluation Metrics (Unrounded Predictions)
- **Test split (n=15):** Accuracy = `15/15`, MAE = `1.5629`, MAPE = `3.5083%` (`3.51%`), RMSE = `2.0351` (`2.04`).
- **Train split (n=33):** Accuracy = `33/33`, MAE = `2.5472`, MAPE = `4.9572%`, RMSE = `2.9944`.
- **S04 worked example (v2):** `sum_alpha = 1.5238`, `Z = 69.57` (`beli_bal`).

## Reproducibility
Run `python build_v2_release.py` from `Streamlit-Repo/` to regenerate every artifact in `repaired_v2/` from `references/`.

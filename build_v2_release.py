"""Reproducible builder for the repaired Section 3.6.2 Sugeno model (v2.0.0).

Reads ONLY from references/ (read-only) and writes versioned outputs to
repaired_v2/ without modifying references/ or existing v1 files.
Zero hardcoded consequents, predictions, or metrics.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from sugeno_engine import (
    CATEGORY_MAP_FROM_LABEL,
    LOW_ALPHA_THRESHOLD,
    PARITY_TOLERANCE,
    TERM_MAP_FROM_LABEL,
    SugenoEngine,
    compute_rebuilt_rules_v2,
    evaluate_split,
    load_dataset,
    sha256_file,
)

ROOT = Path(__file__).resolve().parent
REFS = ROOT / "references"
OUT = ROOT


def build_variables_block(mf_spec: dict) -> dict:
    variables = {}
    weight_key_map = {
        "X1": "calibration_weight_w1",
        "X2": "calibration_weight_w2",
        "X3": "calibration_weight_w3",
        "X4": "calibration_weight_w4",
    }
    for var_id in ("X1", "X2", "X3", "X4"):
        v = mf_spec["variables"][var_id]
        wk = weight_key_map[var_id]
        entry = {
            "unit": v["unit"].replace("score ", "scale_"),
            "input_type": "integer",
            "universe": v["universe"],
            "calibration_weight": {TERM_MAP_FROM_LABEL[k]: val for k, val in v[wk].items()},
            "linguistic_sets": {
                TERM_MAP_FROM_LABEL[term]: {
                    "type": s["type"],
                    "params": s["params"],
                }
                for term, s in v["linguistic_sets"].items()
            },
        }
        if "stats_n33" in v:
            entry["stats_n33"] = v["stats_n33"]
        if var_id == "X2":
            entry["distribution_note"] = (
                "Right-skewed due to high volume of CAT_05 (300-585 pcs/bln). "
                "Curves are distributed proportionally over [0, 600] rather than centered on median 145."
            )
            entry["weight_note"] = (
                "w2 = 4 (~12% of max_total_weight 34) acts as a fine adjustment so natural volume "
                "differences across categories do not bias smaller-volume categories."
            )
        variables[var_id] = entry
    return variables


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    mf_spec = json.loads((REFS / "fuzzy_membership_spec.json").read_text(encoding="utf-8"))
    band_spec = json.loads((REFS / "decision_band_cutoffs.json").read_text(encoding="utf-8"))
    with (REFS / "rule_base_81.csv").open(newline="", encoding="utf-8") as f:
        old_rule_rows = list(csv.DictReader(f))
    dataset_rows = load_dataset(REFS / "dataset_48_anonymized.csv")

    train_rows = [r for r in dataset_rows if r["split"] == "train"]
    test_rows = [r for r in dataset_rows if r["split"] == "test"]
    if len(train_rows) != 33 or len(test_rows) != 15:
        raise RuntimeError(f"Unexpected split: train={len(train_rows)}, test={len(test_rows)}")

    rebuilt_rules, audit_rows = compute_rebuilt_rules_v2(mf_spec, old_rule_rows, train_rows)

    n_empirical = sum(1 for r in rebuilt_rules if r["source_flag"] == "empirical")
    n_calibrated = len(rebuilt_rules) - n_empirical
    n_low_alpha = sum(
        1
        for r in rebuilt_rules
        if r["sum_alpha_train"] is not None and r["sum_alpha_train"] < LOW_ALPHA_THRESHOLD
    )
    n_solid = n_empirical - n_low_alpha

    decision_bands = [
        {
            "category_id": "tunda_beli",
            "condition": "0 <= Y < 35",
            "lower": 0,
            "upper": 35,
            "lower_inclusive": True,
            "upper_inclusive": False,
        },
        {
            "category_id": "pertimbangkan",
            "condition": "35 <= Y <= 65",
            "lower": 35,
            "upper": 65,
            "lower_inclusive": True,
            "upper_inclusive": True,
        },
        {
            "category_id": "beli_bal",
            "condition": "65 < Y <= 100",
            "lower": 65,
            "upper": 100,
            "lower_inclusive": False,
            "upper_inclusive": True,
        },
    ]

    rules_v2 = {
        "schema_version": "2.0.0",
        "release_tag": "v2.0.0",
        "method": "zero_order_takagi_sugeno",
        "consequent_policy": "section_3_6_2_empirical_if_support_gt_zero",
        "t_norm": "min",
        "defuzzification": "weighted_average",
        "base_constant": mf_spec["base_constant"],
        "max_total_weight": mf_spec["max_total_weight"],
        "consequent_formula": mf_spec["calibrated_consequent_formula"],
        "output_universe": band_spec["universe"],
        "output_range_formula": mf_spec["output_range_from_formula"],
        "low_alpha_threshold": LOW_ALPHA_THRESHOLD,
        "parity_tolerance": PARITY_TOLERANCE,
        "domain_scope": "non_perishable_clothing_thrift_bale",
        "error_codes": [
            "ERR_INVALID_INPUT",
            "ERR_ZERO_ALPHA",
            "ERR_CHECKSUM_MISMATCH",
        ],
        "coverage_metadata": {
            "dataset_total": len(dataset_rows),
            "train_count": len(train_rows),
            "test_count": len(test_rows),
            "total_rules": len(rebuilt_rules),
            "triggered_rules_train": n_empirical,
            "untriggered_rules_train": n_calibrated,
            "solid_triggered_rules_train": n_solid,
            "low_alpha_rules_train": n_low_alpha,
            "low_alpha_threshold": LOW_ALPHA_THRESHOLD,
            "empirical_flag_rules": n_empirical,
            "calibrated_flag_rules": n_calibrated,
        },
        "decision_bands": decision_bands,
        "training_ranges": {
            CATEGORY_MAP_FROM_LABEL[k]: v for k, v in band_spec["training_ranges"].items()
        },
        "midpoint_calculations": {
            "tunda_beli_vs_pertimbangkan": band_spec["midpoint_calculations"]["Tunda_Beli_vs_Pertimbangkan"],
            "pertimbangkan_vs_beli_bal": band_spec["midpoint_calculations"]["Pertimbangkan_vs_Beli_Bal"],
        },
        "variables": build_variables_block(mf_spec),
        "rules": rebuilt_rules,
    }

    rules_v2_path = OUT / "rules_sugeno_v2.json"
    rules_v2_path.write_text(json.dumps(rules_v2, indent=2) + "\n", encoding="utf-8")

    # Save rule_base_81_v2.csv
    rule_csv_path = OUT / "rule_base_81_v2.csv"
    with rule_csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["rule_id", "X1", "X2", "X3", "X4", "source_flag", "sum_alpha_train", "z_i"])
        for r in rebuilt_rules:
            sa = f"{r['sum_alpha_train']:.6f}" if r["sum_alpha_train"] is not None else ""
            writer.writerow(
                [
                    r["rule_id"],
                    r["antecedents"]["X1"],
                    r["antecedents"]["X2"],
                    r["antecedents"]["X3"],
                    r["antecedents"]["X4"],
                    r["source_flag"],
                    sa,
                    f"{r['z_i']:.6f}",
                ]
            )

    # Save rule_support_audit.csv
    audit_csv_path = OUT / "rule_support_audit.csv"
    with audit_csv_path.open("w", newline="", encoding="utf-8") as f:
        fieldnames = list(audit_rows[0].keys())
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(audit_rows)

    # Evaluate rebuilt v2 model on train and test splits
    engine_v2 = SugenoEngine.from_json(rules_v2_path)
    test_eval = evaluate_split(engine_v2, test_rows)
    train_eval = evaluate_split(engine_v2, train_rows)

    # Save test_predictions_v2.csv
    pred_csv_path = OUT / "test_predictions_v2.csv"
    with pred_csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "ID",
                "X1",
                "X2",
                "X3",
                "X4",
                "y_actual",
                "z_pred_exact",
                "z_pred_rounded",
                "error",
                "abs_error",
                "pct_error",
                "sum_alpha",
                "is_low_alpha",
                "predicted_category_id",
                "actual_category_id",
                "category_match",
                "triggered_rules",
            ]
        )
        for p in test_eval["predictions"]:
            tr_str = "; ".join(
                f"{t['rule_id']}(a={t['alpha']:.6f},z={t['z_i']:.6f})" for t in p["triggered_rules"]
            )
            writer.writerow(
                [
                    p["id"],
                    p["inputs"]["X1"],
                    p["inputs"]["X2"],
                    p["inputs"]["X3"],
                    p["inputs"]["X4"],
                    int(p["y_actual"]),
                    f"{p['z_pred_exact']:.6f}",
                    f"{p['z_pred_rounded']:.2f}",
                    f"{p['error']:+.6f}",
                    f"{p['abs_error']:.6f}",
                    f"{p['pct_error']:.6f}",
                    f"{p['sum_alpha']:.6f}",
                    str(p["is_low_alpha"]).lower(),
                    p["predicted_category_id"],
                    p["actual_category_id"],
                    str(p["category_match"]).lower(),
                    tr_str,
                ]
            )

    # Save test_vectors_v2.json (15 golden test cases + edge cases)
    golden_vectors = [
        {
            "id": p["id"],
            "group": "test_split_15",
            "inputs": p["inputs"],
            "actual_expert_score": int(p["y_actual"]),
            "actual_category_id": p["actual_category_id"],
            "expected_sum_alpha": round(p["sum_alpha"], 6),
            "expected_z_score": p["z_pred_rounded"],
            "expected_z_score_exact": round(p["z_pred_exact"], 6),
            "expected_category_id": p["predicted_category_id"],
            "expected_error": None,
            "tolerance": PARITY_TOLERANCE,
            "triggered_rules": p["triggered_rules"],
        }
        for p in test_eval["predictions"]
    ]

    edge_specs = [
        ("EDGE_MIN_INPUT", "min_max", {"X1": 0, "X2": 0, "X3": 1, "X4": 1}),
        ("EDGE_MAX_INPUT", "min_max", {"X1": 150, "X2": 600, "X3": 10, "X4": 3}),
        ("EDGE_MIN_OUTPUT", "min_max", {"X1": 150, "X2": 0, "X3": 1, "X4": 1}),
        ("EDGE_MAX_OUTPUT", "min_max", {"X1": 0, "X2": 600, "X3": 10, "X4": 3}),
        ("EDGE_BOUNDARY_MF_CENTER", "boundary", {"X1": 75, "X2": 275, "X3": 6, "X4": 2}),
        ("EDGE_BOUNDARY_MF_OVERLAP", "boundary", {"X1": 50, "X2": 200, "X3": 5, "X4": 2}),
    ]
    edge_cases = []
    for cid, grp, inp in edge_specs:
        res = engine_v2.infer(inp)
        edge_cases.append(
            {
                "id": cid,
                "group": grp,
                "inputs": inp,
                "expected_sum_alpha": round(res.sum_alpha, 6),
                "expected_z_score": res.z_score_rounded,
                "expected_z_score_exact": round(res.z_score, 6) if res.z_score is not None else None,
                "expected_category_id": res.category_id,
                "expected_error": res.error_code,
                "tolerance": PARITY_TOLERANCE,
            }
        )
    edge_cases.extend(
        [
            {
                "id": "EDGE_ZERO_ALPHA",
                "group": "zero_alpha",
                "synthetic_test_mode": "empty_rule_set",
                "inputs": {"X1": 75, "X2": 275, "X3": 6, "X4": 2},
                "expected_sum_alpha": 0.0,
                "expected_z_score": None,
                "expected_z_score_exact": None,
                "expected_category_id": None,
                "expected_error": "ERR_ZERO_ALPHA",
                "tolerance": None,
            },
            {
                "id": "EDGE_INVALID_FLOAT",
                "group": "invalid_input",
                "inputs": {"X1": 55.5, "X2": 120, "X3": 7, "X4": 2},
                "expected_sum_alpha": None,
                "expected_z_score": None,
                "expected_z_score_exact": None,
                "expected_category_id": None,
                "expected_error": "ERR_INVALID_INPUT",
                "tolerance": None,
            },
            {
                "id": "EDGE_INVALID_OUT_OF_RANGE",
                "group": "invalid_input",
                "inputs": {"X1": 151, "X2": -1, "X3": 11, "X4": 4},
                "expected_sum_alpha": None,
                "expected_z_score": None,
                "expected_z_score_exact": None,
                "expected_category_id": None,
                "expected_error": "ERR_INVALID_INPUT",
                "tolerance": None,
            },
        ]
    )

    test_vectors_v2 = {
        "schema_version": "2.0.0",
        "release_tag": "v2.0.0",
        "rules_ref": "rules_sugeno_v2.json",
        "parity_contract": {
            "category_match_required": "15/15",
            "max_abs_z_diff": PARITY_TOLERANCE,
            "zero_alpha_error_code": "ERR_ZERO_ALPHA",
            "invalid_input_error_code": "ERR_INVALID_INPUT",
        },
        "golden_vector_count": len(golden_vectors),
        "edge_case_count": len(edge_cases),
        "golden_vectors": golden_vectors,
        "edge_cases": edge_cases,
    }
    vectors_v2_path = OUT / "test_vectors_v2.json"
    vectors_v2_path.write_text(json.dumps(test_vectors_v2, indent=2) + "\n", encoding="utf-8")

    # Compare v2 vs old rule_base_81.csv
    changed = [r for r in audit_rows if abs(float(r["delta_z"])) > 1e-6 or r["old_source_flag"] != r["new_source_flag"]]
    r35_audit = next(r for r in audit_rows if r["rule_id"] == "R35")
    s04_pred = next(p for p in test_eval["predictions"] if p["id"] == "S04")

    report_lines = [
        "# Model Validation Report — Repaired Sugeno v2.0.0",
        "",
        "## Summary",
        f"- **Rule base:** `81` total rules (`{n_empirical}` empirical with `sum_alpha_train > 0`, `{n_calibrated}` calibrated with `sum_alpha_train == 0`).",
        f"- **Support breakdown:** `{n_solid}` solid empirical (`sum_alpha >= 0.5`), `{n_low_alpha}` low-alpha empirical (`sum_alpha < 0.5`), `{n_calibrated}` calibrated.",
        f"- **Changed vs v1 (`references/rule_base_81.csv`):** `{len(changed)}` rules updated.",
        f"- **R35 audit:** `sum_alpha_train = {r35_audit['sum_alpha_train']}`, `z_i = {r35_audit['new_z_i']}`, activating train rows: `{r35_audit['activating_train_ids']}`.",
        "",
        "## Evaluation Metrics (Unrounded Predictions)",
        f"- **Test split (n=15):** Accuracy = `{test_eval['category_hits']}/15`, MAE = `{test_eval['mae']:.4f}`, MAPE = `{test_eval['mape']:.4f}%` (`{test_eval['mape']:.2f}%`), RMSE = `{test_eval['rmse']:.4f}` (`{test_eval['rmse']:.2f}`).",
        f"- **Train split (n=33):** Accuracy = `{train_eval['category_hits']}/33`, MAE = `{train_eval['mae']:.4f}`, MAPE = `{train_eval['mape']:.4f}%`, RMSE = `{train_eval['rmse']:.4f}`.",
        f"- **S04 worked example (v2):** `sum_alpha = {s04_pred['sum_alpha']:.4f}`, `Z = {s04_pred['z_pred_rounded']:.2f}` (`{s04_pred['predicted_category_id']}`).",
        "",
        "## Reproducibility",
        "Run `python build_v2_release.py` from `Streamlit-Repo/` to regenerate every v2.0.0 artifact from `references/`.",
        "",
    ]
    report_path = OUT / "model_validation_report.md"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")

    # Generate SHA256SUMS.txt for v2.0.0
    pinned_files = [
        "rules_sugeno_v2.json",
        "test_vectors_v2.json",
        "rule_base_81_v2.csv",
        "test_predictions_v2.csv",
        "rule_support_audit.csv",
    ]
    sums_lines = ["# release_tag: v2.0.0"]
    for name in pinned_files:
        digest = sha256_file(OUT / name)
        sums_lines.append(f"{digest}  {name}")
    sums_path = OUT / "SHA256SUMS.txt"
    sums_path.write_text("\n".join(sums_lines) + "\n", encoding="utf-8")

    print("Built v2.0.0 artifacts at repository root successfully:")
    print(f"  empirical={n_empirical}, solid={n_solid}, low_alpha={n_low_alpha}, calibrated={n_calibrated}")
    print(f"  R35: sum_alpha_train={r35_audit['sum_alpha_train']}, z_i={r35_audit['new_z_i']}, train={r35_audit['activating_train_ids']}")
    print(f"  S04: sum_alpha={s04_pred['sum_alpha']:.4f}, Z={s04_pred['z_pred_rounded']:.2f}")
    print(f"  Test (15): {test_eval['category_hits']}/15, MAE={test_eval['mae']:.4f}, MAPE={test_eval['mape']:.4f}%, RMSE={test_eval['rmse']:.4f}")
    print(f"  Changed rules vs v1: {len(changed)}")


if __name__ == "__main__":
    main()

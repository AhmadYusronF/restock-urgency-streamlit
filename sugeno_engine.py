"""Zero-Order Takagi-Sugeno fuzzy inference engine for Restock Urgency.

Pure Python standard-library implementation so core inference, validation,
checksum verification, and training-coverage auditing have zero external
runtime dependencies.

Language-agnostic machine contracts:
- category_id: "tunda_beli" | "pertimbangkan" | "beli_bal"
- error_code:  "ERR_INVALID_INPUT" | "ERR_ZERO_ALPHA" | "ERR_CHECKSUM_MISMATCH"
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Integer-only input bounds (DEC-05 / DEC-09)
INPUT_BOUNDS: dict[str, tuple[int, int]] = {
    "X1": (0, 150),
    "X2": (0, 600),
    "X3": (1, 10),
    "X4": (1, 3),
}

LOW_ALPHA_THRESHOLD: float = 0.5
PARITY_TOLERANCE: float = 0.05

CATEGORY_MAP_FROM_LABEL: dict[str, str] = {
    "Tunda Beli": "tunda_beli",
    "Pertimbangkan": "pertimbangkan",
    "Beli Bal": "beli_bal",
}

TERM_MAP_FROM_LABEL: dict[str, str] = {
    "Sedikit": "sedikit",
    "Sedang": "sedang",
    "Banyak": "banyak",
    "Rendah": "rendah",
    "Tinggi": "tinggi",
    "Sepi": "sepi",
    "Normal": "normal",
    "Ramai": "ramai",
}

ERR_INVALID_INPUT = "ERR_INVALID_INPUT"
ERR_ZERO_ALPHA = "ERR_ZERO_ALPHA"
ERR_CHECKSUM_MISMATCH = "ERR_CHECKSUM_MISMATCH"


@dataclass(frozen=True)
class TriggeredRule:
    rule_id: str
    alpha: float
    z_i: float
    source_flag: str
    contribution: float


@dataclass(frozen=True)
class InferenceResult:
    ok: bool
    inputs: dict[str, Any]
    memberships: dict[str, dict[str, float]] = field(default_factory=dict)
    triggered_rules: list[TriggeredRule] = field(default_factory=list)
    sum_alpha: float = 0.0
    z_score: float | None = None
    z_score_rounded: float | None = None
    category_id: str | None = None
    is_low_alpha: bool = False
    error_code: str | None = None
    error_message: str | None = None


def evaluate_membership(set_spec: dict[str, Any], x: float) -> float:
    """Evaluate left_shoulder, triangular, or right_shoulder membership degree."""
    mf_type = set_spec["type"]
    params = set_spec["params"]
    if mf_type == "left_shoulder":
        a, b = params["a"], params["b"]
        if x <= a:
            return 1.0
        if x >= b:
            return 0.0
        return (b - x) / (b - a)
    if mf_type == "triangular":
        a, b, c = params["a"], params["b"], params["c"]
        if x <= a or x >= c:
            return 0.0
        if x <= b:
            return (x - a) / (b - a)
        return (c - x) / (c - b)
    if mf_type == "right_shoulder":
        a, b = params["a"], params["b"]
        if x <= a:
            return 0.0
        if x >= b:
            return 1.0
        return (x - a) / (b - a)
    raise ValueError(f"Unsupported membership function type: {mf_type}")


def validate_inputs(inputs: dict[str, Any]) -> tuple[bool, str | None]:
    """Validate strict integer-only inputs within [X1..X4] bounds."""
    for var_id, (lo, hi) in INPUT_BOUNDS.items():
        if var_id not in inputs:
            return False, f"Variabel {var_id} wajib diisi (bilangan bulat {lo}–{hi})."
        val = inputs[var_id]
        # Reject booleans (subclass of int in Python), floats, strings, None, etc.
        if isinstance(val, bool) or not isinstance(val, int):
            return (
                False,
                f"Variabel {var_id} harus bilangan bulat ({lo}–{hi}), bukan desimal atau teks.",
            )
        if val < lo or val > hi:
            return (
                False,
                f"Variabel {var_id} berada di luar rentang valid ({lo}–{hi}).",
            )
    return True, None


def classify_score(z: float) -> str:
    """Apply decision band cutoffs: [0, 35), [35, 65], (65, 100]."""
    if z < 35.0:
        return "tunda_beli"
    if z <= 65.0:
        return "pertimbangkan"
    return "beli_bal"


def format_id_decimal(value: float, decimals: int = 2) -> str:
    """Format float using Indonesian decimal comma for display copy."""
    return f"{value:.{decimals}f}".replace(".", ",")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_checksums(sums_path: Path, base_dir: Path | None = None) -> dict[str, Any]:
    """Verify SHA256SUMS.txt entries. Never raises silently."""
    root = base_dir if base_dir is not None else sums_path.parent
    if not sums_path.exists():
        return {
            "ok": False,
            "error_code": ERR_CHECKSUM_MISMATCH,
            "release_tag": None,
            "checked": [],
            "mismatches": [f"Missing manifest: {sums_path.name}"],
        }
    release_tag = None
    checked: list[dict[str, Any]] = []
    mismatches: list[str] = []
    for raw_line in sums_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#"):
            if "release_tag:" in line:
                release_tag = line.split("release_tag:", 1)[1].strip()
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            mismatches.append(f"Malformed line: {line}")
            continue
        expected, rel_name = parts[0].strip(), parts[1].strip()
        target = root / rel_name
        if not target.exists():
            mismatches.append(f"Missing file: {rel_name}")
            checked.append({"file": rel_name, "expected": expected, "actual": None, "ok": False})
            continue
        actual = sha256_file(target)
        ok = actual == expected
        checked.append({"file": rel_name, "expected": expected, "actual": actual, "ok": ok})
        if not ok:
            mismatches.append(f"Checksum mismatch: {rel_name}")
    return {
        "ok": len(mismatches) == 0 and len(checked) > 0,
        "error_code": None if (len(mismatches) == 0 and len(checked) > 0) else ERR_CHECKSUM_MISMATCH,
        "release_tag": release_tag,
        "checked": checked,
        "mismatches": mismatches,
    }


def load_rule_pack(path: Path) -> dict[str, Any]:
    """Load a rule-pack JSON file read-only."""
    with path.open(encoding="utf-8") as f:
        return json.load(f)


class SugenoEngine:
    """Immutable Zero-Order Takagi-Sugeno inference engine."""

    def __init__(self, rule_pack: dict[str, Any]) -> None:
        self._rule_pack = rule_pack
        self._variables = rule_pack["variables"]
        self._rules = rule_pack["rules"]
        self._low_alpha_threshold = float(rule_pack.get("low_alpha_threshold", LOW_ALPHA_THRESHOLD))

    @classmethod
    def from_json(cls, path: Path) -> "SugenoEngine":
        return cls(load_rule_pack(path))

    @property
    def rule_pack(self) -> dict[str, Any]:
        return self._rule_pack

    @property
    def release_tag(self) -> str:
        return str(self._rule_pack.get("release_tag", "unknown"))

    @property
    def rules(self) -> list[dict[str, Any]]:
        return self._rules

    def fuzzify(self, inputs: dict[str, int]) -> dict[str, dict[str, float]]:
        return {
            var_id: {
                term: evaluate_membership(set_spec, inputs[var_id])
                for term, set_spec in self._variables[var_id]["linguistic_sets"].items()
            }
            for var_id in ("X1", "X2", "X3", "X4")
        }

    def infer(
        self,
        inputs: dict[str, Any],
        *,
        rules_override: list[dict[str, Any]] | None = None,
    ) -> InferenceResult:
        """Run inference. Returns ERR_INVALID_INPUT or ERR_ZERO_ALPHA on guard failure.

        `rules_override` is strictly ephemeral in-memory (e.g., for testing
        ERR_ZERO_ALPHA with an empty rule list). Never mutates the loaded pack.
        """
        valid, err_msg = validate_inputs(inputs)
        if not valid:
            return InferenceResult(
                ok=False,
                inputs=dict(inputs),
                error_code=ERR_INVALID_INPUT,
                error_message=err_msg,
            )

        clean_inputs = {k: inputs[k] for k in ("X1", "X2", "X3", "X4")}
        memberships = self.fuzzify(clean_inputs)
        active_rules = self._rules if rules_override is None else rules_override

        triggered: list[TriggeredRule] = []
        numerator = 0.0
        denominator = 0.0

        for rule in active_rules:
            ant = rule["antecedents"]
            alpha = min(
                memberships["X1"][ant["X1"]],
                memberships["X2"][ant["X2"]],
                memberships["X3"][ant["X3"]],
                memberships["X4"][ant["X4"]],
            )
            if alpha > 0.0:
                z_i = float(rule["z_i"])
                contrib = alpha * z_i
                triggered.append(
                    TriggeredRule(
                        rule_id=rule["rule_id"],
                        alpha=alpha,
                        z_i=z_i,
                        source_flag=rule.get("source_flag", "calibrated"),
                        contribution=contrib,
                    )
                )
                numerator += contrib
                denominator += alpha

        if denominator == 0.0:
            return InferenceResult(
                ok=False,
                inputs=clean_inputs,
                memberships=memberships,
                triggered_rules=[],
                sum_alpha=0.0,
                z_score=None,
                z_score_rounded=None,
                category_id=None,
                is_low_alpha=True,
                error_code=ERR_ZERO_ALPHA,
                error_message=(
                    "Tidak ada aturan yang aktif (sum_alpha = 0). "
                    "Sistem tidak menggunakan nilai fallback diam-diam."
                ),
            )

        z = numerator / denominator
        return InferenceResult(
            ok=True,
            inputs=clean_inputs,
            memberships=memberships,
            triggered_rules=triggered,
            sum_alpha=denominator,
            z_score=z,
            z_score_rounded=round(z, 2),
            category_id=classify_score(z),
            is_low_alpha=denominator < self._low_alpha_threshold,
            error_code=None,
            error_message=None,
        )

    def sweep_x2(
        self,
        base_inputs: dict[str, int],
        *,
        step: int = 10,
    ) -> list[dict[str, Any]]:
        """Ephemeral read-only sweep across X2 in [0, 600] (THR-05)."""
        points: list[dict[str, Any]] = []
        lo, hi = INPUT_BOUNDS["X2"]
        for x2 in range(lo, hi + 1, step):
            inp = dict(base_inputs)
            inp["X2"] = x2
            res = self.infer(inp)
            if res.ok and res.z_score is not None:
                points.append(
                    {
                        "X2": x2,
                        "z_score": res.z_score,
                        "z_score_rounded": res.z_score_rounded,
                        "sum_alpha": res.sum_alpha,
                        "category_id": res.category_id,
                        "is_low_alpha": res.is_low_alpha,
                    }
                )
        return points


def load_dataset(csv_path: Path) -> list[dict[str, Any]]:
    """Load dataset_48_anonymized.csv with typed integer/float fields."""
    rows: list[dict[str, Any]] = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(
                {
                    "id": r["ID"],
                    "category_anon": r["Kategori_Anonim"],
                    "period": r["Periode"],
                    "inputs": {
                        "X1": int(r["X1_Sisa_Stok_pcs"]),
                        "X2": int(r["X2_Terjual_pcs_bln"]),
                        "X3": int(r["X3_Cuaca_Tren_1_10"]),
                        "X4": int(r["X4_Momentum_Bulan_1_3"]),
                    },
                    "y_actual": float(r["Y_num_Skor_Pakar"]),
                    "actual_category_id": CATEGORY_MAP_FROM_LABEL[r["Y_kat_Keputusan_Aktual"]],
                    "split": r["Split"],
                }
            )
    return rows


def evaluate_split(engine: SugenoEngine, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute MAE, MAPE, RMSE, and category accuracy from unrounded predictions."""
    details: list[dict[str, Any]] = []
    abs_errors: list[float] = []
    sq_errors: list[float] = []
    ape_list: list[float] = []
    category_hits = 0

    for row in rows:
        res = engine.infer(row["inputs"])
        if not res.ok or res.z_score is None:
            raise RuntimeError(f"Inference failed on {row['id']}: {res.error_code}")
        y_true = row["y_actual"]
        y_pred = res.z_score
        err = y_pred - y_true
        abs_err = abs(err)
        pct_err = (abs_err / y_true) * 100.0 if y_true != 0 else float("nan")
        hit = res.category_id == row["actual_category_id"]
        if hit:
            category_hits += 1
        abs_errors.append(abs_err)
        sq_errors.append(err * err)
        ape_list.append(pct_err)
        details.append(
            {
                "id": row["id"],
                "inputs": row["inputs"],
                "y_actual": y_true,
                "z_pred_exact": y_pred,
                "z_pred_rounded": round(y_pred, 2),
                "error": err,
                "abs_error": abs_err,
                "pct_error": pct_err,
                "sum_alpha": res.sum_alpha,
                "is_low_alpha": res.is_low_alpha,
                "predicted_category_id": res.category_id,
                "actual_category_id": row["actual_category_id"],
                "category_match": hit,
                "triggered_rules": [
                    {
                        "rule_id": tr.rule_id,
                        "alpha": tr.alpha,
                        "z_i": tr.z_i,
                        "source_flag": tr.source_flag,
                    }
                    for tr in res.triggered_rules
                ],
            }
        )

    n = len(rows)
    mae = sum(abs_errors) / n
    mape = sum(ape_list) / n
    rmse = math.sqrt(sum(sq_errors) / n)
    return {
        "count": n,
        "category_hits": category_hits,
        "accuracy_pct": (category_hits / n) * 100.0,
        "mae": mae,
        "mape": mape,
        "rmse": rmse,
        "predictions": details,
    }


def compute_rebuilt_rules_v2(
    mf_spec: dict[str, Any],
    rule_base_rows: list[dict[str, str]],
    train_rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Rebuild all 81 rule consequents per Section 3.6.2 (zero hardcoding).

    - If sum_alpha_train > 0: empirical consequent z_i = sum(alpha_ij * y_j) / sum(alpha_ij)
    - If sum_alpha_train == 0: calibrated consequent z_i = base + w1 + w2 + w3 + w4
    """
    base = mf_spec["base_constant"]
    weights = {
        "X1": {TERM_MAP_FROM_LABEL[k]: v for k, v in mf_spec["variables"]["X1"]["calibration_weight_w1"].items()},
        "X2": {TERM_MAP_FROM_LABEL[k]: v for k, v in mf_spec["variables"]["X2"]["calibration_weight_w2"].items()},
        "X3": {TERM_MAP_FROM_LABEL[k]: v for k, v in mf_spec["variables"]["X3"]["calibration_weight_w3"].items()},
        "X4": {TERM_MAP_FROM_LABEL[k]: v for k, v in mf_spec["variables"]["X4"]["calibration_weight_w4"].items()},
    }
    sets_by_var = {
        var_id: {
            TERM_MAP_FROM_LABEL[term]: {"type": s["type"], "params": s["params"]}
            for term, s in mf_spec["variables"][var_id]["linguistic_sets"].items()
        }
        for var_id in ("X1", "X2", "X3", "X4")
    }

    # Precompute membership degrees for all 33 training records
    train_mus: list[tuple[dict[str, Any], dict[str, dict[str, float]]]] = []
    for row in train_rows:
        mus = {
            var_id: {
                term: evaluate_membership(s, row["inputs"][var_id])
                for term, s in sets_by_var[var_id].items()
            }
            for var_id in ("X1", "X2", "X3", "X4")
        }
        train_mus.append((row, mus))

    rebuilt_rules: list[dict[str, Any]] = []
    audit_rows: list[dict[str, Any]] = []

    for r in rule_base_rows:
        ant = {
            "X1": TERM_MAP_FROM_LABEL[r["X1_Sisa_Stok"]],
            "X2": TERM_MAP_FROM_LABEL[r["X2_Terjual"]],
            "X3": TERM_MAP_FROM_LABEL[r["X3_Cuaca_Tren"]],
            "X4": TERM_MAP_FROM_LABEL[r["X4_Momentum"]],
        }
        sum_alpha = 0.0
        weighted_y = 0.0
        activating_ids: list[str] = []

        for row, mus in train_mus:
            alpha = min(
                mus["X1"][ant["X1"]],
                mus["X2"][ant["X2"]],
                mus["X3"][ant["X3"]],
                mus["X4"][ant["X4"]],
            )
            if alpha > 0.0:
                sum_alpha += alpha
                weighted_y += alpha * row["y_actual"]
                activating_ids.append(f"{row['id']}({alpha:.6f})")

        calibrated_z = float(
            base
            + weights["X1"][ant["X1"]]
            + weights["X2"][ant["X2"]]
            + weights["X3"][ant["X3"]]
            + weights["X4"][ant["X4"]]
        )
        old_z = float(r["z_i"])
        old_flag = r["source_flag"]

        if sum_alpha > 0.0:
            z_new = weighted_y / sum_alpha
            source_flag = "empirical"
            sa_out: float | None = sum_alpha
            formula_note = "sum(alpha_ij * y_j) / sum(alpha_ij)"
        else:
            z_new = calibrated_z
            source_flag = "calibrated"
            sa_out = None
            formula_note = "56 + w1 + w2 + w3 + w4"

        rebuilt_rules.append(
            {
                "rule_id": r["rule_id"],
                "antecedents": ant,
                "source_flag": source_flag,
                "sum_alpha_train": sa_out,
                "z_i": z_new,
            }
        )
        audit_rows.append(
            {
                "rule_id": r["rule_id"],
                "X1": ant["X1"],
                "X2": ant["X2"],
                "X3": ant["X3"],
                "X4": ant["X4"],
                "old_source_flag": old_flag,
                "old_z_i": old_z,
                "new_source_flag": source_flag,
                "sum_alpha_train": f"{sa_out:.6f}" if sa_out is not None else "",
                "low_alpha": "true" if (sa_out is not None and sa_out < LOW_ALPHA_THRESHOLD) else "false",
                "new_z_i": f"{z_new:.6f}",
                "delta_z": f"{z_new - old_z:+.6f}",
                "calibrated_z_i": f"{calibrated_z:.2f}",
                "source_formula": formula_note,
                "activating_train_ids": "; ".join(activating_ids),
            }
        )

    return rebuilt_rules, audit_rows

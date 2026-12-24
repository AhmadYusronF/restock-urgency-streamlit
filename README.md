# Restock Urgency — Streamlit Evidence Lab

Interactive Python / Streamlit verification lab for the **Restock Urgency Decision Support** Zero-Order Takagi-Sugeno fuzzy inference engine (`v2.0.0`). Part of the three-repo ecosystem anchored by the main landing hub **`restock-urgency`** and paired with the offline Android client **`restock-urgency-flutter`**.

**Rule Pack:** `v2.0.0` · **Python / Streamlit:** `>= 1.38.0` · **Tests:** `pytest` (`9/9` passing)

## Ecosystem

| Surface | Repository | Role |
|---|---|---|
| **Landing Hub** | `restock-urgency` | Main public showcase, `S04` walkthrough, ToS & Privacy pages |
| **Streamlit Lab** *(this repo)* | `restock-urgency-streamlit` | Reference Python engine, sensitivity sweep, `33:15` evaluation & checksums |
| **Android APK** | `restock-urgency-flutter` | Offline-first store-floor calculator (`Android 10+` / API 29) |

## What It Does

- Runs the reference Zero-Order Takagi-Sugeno engine on four integer inputs (`X1–X4`) for clothing and thrift-bale restocking (`pcs` / `pcs/bln`).
- Displays decision thresholds (`< 35` **Tunda Beli**, `35–65` **Pertimbangkan**, `> 65` **Beli Bal**), triggered rules, and weighted defuzzification (`S04` → `69,57` **Beli Bal**).
- Includes read-only `X2` sensitivity exploration (never mutates the pinned rule file), `33:15` evaluation metrics, and `ERR_ZERO_ALPHA` handling when `sum_alpha == 0`.
- Verifies rule-pack integrity against `SHA256SUMS.txt` (`v2.0.0`).

## Local Setup & Verification

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
pytest -v
streamlit run app.py
```

### Checksum Verification (`v2.0.0`)

```bash
# macOS / Linux
sha256sum -c SHA256SUMS.txt
```

```text
# release_tag: v2.0.0
87954641031662bf0cab8571e93da2c63a40918dced7c0ca5a94e098bad7f146  rules_sugeno_v2.json
25e319f5ddc27cfd119bf90a320ed9f4dd0d071f8c9b7f3c8cbbe53578ada6c9  test_vectors_v2.json
99b50751cd591276d3df74bbeb711d46bf6ac836b726f007f4d3f95e19f5786a  rule_base_81_v2.csv
3286cbbe4c8f4c7a181bfc9a3cb3d7f4d159d666465c0771fde4b37eaaf6c2bb  test_predictions_v2.csv
3472758462dc50cc6a8f1c6e1b123a6fa6ee8881ea2fba3bf895d4909c242a63  rule_support_audit.csv
```

## Baseline Metrics (`v2.0.0`)

| Metric | Value |
|---|---|
| Dataset split | `48` samples (`33` training / `15` test) across `8` clothing categories |
| Rule base | `81` rules (`31` empirical: `18` solid + `13` low-alpha; `50` calibrated) |
| Worked example (`S04`) | `X1=55, X2=120, X3=7, X4=2` → `Z = 69,57` (`Beli Bal`, `R05/R08/R32/R35`) |
| `MAPE` / `RMSE` | `3.51%` / `2.04` |
| Category accuracy | `15/15` (`100%`) |

## Repository Structure

```text
.
├── app.py                     # Streamlit verification workbench UI
├── sugeno_engine.py           # Reference Zero-Order Takagi-Sugeno engine
├── build_v2_release.py        # Rebuilds v2.0.0 rule artifacts & checksums
├── rules_sugeno_v2.json       # Pinned 81-rule v2.0.0 rule pack
├── test_vectors_v2.json       # Golden parity vectors (S04–S47 + edge cases)
├── rule_base_81_v2.csv        # Exported 81-rule table
├── rule_support_audit.csv     # Training support audit per rule
├── test_predictions_v2.csv    # Test-split prediction outputs
├── SHA256SUMS.txt             # Pinned v2.0.0 SHA-256 manifest
├── references/                # Read-only reference dataset & fuzzy specs
├── tests/
│   └── test_sugeno_engine.py  # pytest suite (9 tests)
└── requirements.txt
```

## Scope, Limitations & Privacy

- **Coursework context:** Built as an academic project (*Tugas Mata Kuliah Kecerdasan Komputasi*) for transparent fuzzy inference verification.
- **Recommendation-only:** Scoped to clothing and thrift-bale restocking (`pcs` / `pcs/bln`) — no financial/budgeting calculations, live supplier pricing, or perishable goods.
- **Anonymized:** No business names, regional identifiers, or supplier records are included in public artifacts or UI copy.

## Author & License

Maintained by **Ahmad Yusron Fadil**.

Licensed under the MIT License — add a `LICENSE` file if you plan to accept reuse or forks.

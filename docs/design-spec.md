# Design Spec — `Streamlit-Repo` (Dir S3: Split Control Workbench)

- **Product Name (`DEC-20`):** `Restock Urgency`
- **Role:** Evidence Lab & Single Source of Truth (Zero-Order Takagi-Sugeno)
- **Visual Tokens:** See `docs/brand-design.md`

## 1. Visual Architecture (`DEC-21` — Dir S3)
- **Sticky Left Control Rail (`#151613` dark):**
  - 2×2 lime `+` logo + `Restock Urgency` wordmark (`Lab Verifikasi`).
  - Integer-only controls: `X1` (`Sisa Stok`, `0–150 pcs`), `X2` (`Barang Terjual`, `0–600 pcs/bln`), `X3` (`Cuaca, Tren & Permintaan`, `1–10`), `X4` (`Momentum Bulan`, `1–3`).
  - Quick golden preset chips (`S04`, `S09`, `S47`), active state **`#B5CC45`** with `#151613` ink.
- **Main Analytical Canvas (`#F6F4EC` bone-white):**
  - Crisp `1px` **`#D6D2C4`** hairline dividers (avoid heavy dark cards).
  - Primary text `#1E201B`, high-contrast **`#1F5E34`** green for light-surface `Beli Bal` text/markers, amber `#F5B841` badge whenever `sum_alpha < 0.5`.
  - Keep CSS overrides clean so dark sidebar inputs and light main-canvas tables maintain WCAG AA `>= 4.5:1` contrast.

## 2. Four Focused Views
1. **`Jejak Inferensi`:**
   - Live `S04` trace (`X1=55, X2=120, X3=7, X4=2` → `R05`, `R08`, `R32`, `R35` → `Σα = 1,5238`, `Z = 69,81`, `Beli Bal`), `S07`, and custom integer inputs.
   - 4 compact membership curve plots showing active intersections.
   - Horizontal fired-rule bar chart displaying exact `rule_id`, `α_i`, and `z_i`.
   - `0–100` horizontal decision cutoff ruler with ticks at **`35`** (`Tunda Beli` / `Pertimbangkan`) and **`65`** (`Pertimbangkan` / `Beli Bal`).
2. **`Cakupan & Evaluasi (33:15)`:**
   - Headline metrics: `MAPE 3,51%`, `RMSE 2,04`, `15/15` category accuracy.
   - Visual `81`-rule coverage map explicitly distinguishing: **`10` `empirical`-flag**, **`13` low-alpha (`Σα < 0,5`)**, **`18` solid triggered**, and **`50` untriggered** (`DEC-11`).
3. **`Sensitivitas X2 (Read-Only)`:**
   - Ephemeral in-memory curve sweep (`THR-05` — never mutates `rules_sugeno_v1.json`) + `DEC-15` non-perishable clothing/thrift-bale scope note.
4. **`Ekspor & Transparansi`:**
   - Read-only download/inspection of `rules_sugeno_v1.json`, `test_vectors.json`, and `SHA256SUMS.txt` (`v1.0.0`).
   - Educational coursework (*tugas mata kuliah*), non-financial, `DEC-15` scope, and anonymization disclosures (*`"Kaos cewe"` → `CAT_05`*).

## 3. Data & Error Contracts
- **`rules_sugeno_v1.json` (language-agnostic):** `schema_version: "1.0.0"`, `release_tag`, `method: "zero_order_takagi_sugeno"`, `base_constant: 56`, `max_total_weight: 34`, `output_range_formula: [22, 90]`, `coverage_metadata` (`31` / `13` / `10`), `81` rules (`R35.sum_alpha_train` computed deterministically from `references/dataset_48_anonymized.csv`), `decision_bands` (`[0,35)`, `[35,65]`, `(65,100]`), `low_alpha_threshold: 0.5`.
- **Errors (inline Bahasa Indonesia):** `ERR_INVALID_INPUT` (decimals / out-of-range integers), `ERR_ZERO_ALPHA` (when `sum_alpha == 0` — never silent `0` or `50`), `ERR_CHECKSUM_MISMATCH`.
- **States:** Loading message, empty/reset prompt, persistent `#F5B841` low-alpha warning banner whenever `sum_alpha < 0.5`.

## 4. Visual QA Checklist
- Inspect actual rendered desktop Split Control Workbench across all 4 views.
- Verify dark-rail vs. `#F6F4EC` bone-white contrast (`>= 4.5:1`), `0–100` cutoff ruler ticks (`35`/`65`), `X4` max is `3` (never `12`), and exact `S04` rule values (`R05 α=0.3333 z=66.00`, `R08 α=0.3333 z=74.00`, `R32 α=0.4286 z=53.59`, `R35 α=0.4286 z=85.73`).

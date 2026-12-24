# Restock Urgency — Streamlit

Lab verifikasi Python / Streamlit interaktif untuk mesin inferensi fuzzy Takagi-Sugeno Orde Nol **Restock Urgency Decision Support** (`v2.0.0`). Bagian dari ekosistem tiga repositori yang berpusat pada halaman utama **`restock-urgency`** dan dipasangkan dengan klien Android *offline* **`restock-urgency-flutter`**.

**Paket Aturan:** `v2.0.0` · **Python / Streamlit:** `>= 1.38.0` · **Pengujian:** `pytest` (`9/9` lulus)

## Ekosistem

| Platform | Repositori | Peran |
| --- | --- | --- |
| **Halaman Utama (Landing Hub)** | `restock-urgency` | Etalase publik utama, panduan `S04`, halaman Ketentuan Layanan & Privasi |
| **Lab Streamlit** *(repo ini)* | `restock-urgency-streamlit` | Mesin Python referensi, eksplorasi sensitivitas, evaluasi `33:15` & *checksum* |
| **APK Android** | `restock-urgency-flutter` | Kalkulator toko *offline-first* (`Android 10+` / API 29) |

## Apa yang Dilakukan

* Menjalankan mesin Takagi-Sugeno Orde Nol referensi pada empat input bilangan bulat (`X1–X4`) untuk *restock* pakaian dan bal *thrift* (`pcs` / `pcs/bln`).
* Menampilkan ambang batas keputusan (`< 35` **Tunda Beli**, `35–65` **Pertimbangkan**, `> 65` **Beli Bal**), aturan yang terpicu, dan defuzifikasi terbobot (`S04` → `69,57` **Beli Bal**).
* Menyertakan eksplorasi sensitivitas `X2` bersifat *read-only* (tidak pernah mengubah file aturan yang disematkan), metrik evaluasi `33:15`, dan penanganan `ERR_ZERO_ALPHA` ketika `sum_alpha == 0`.
* Memverifikasi integritas paket aturan terhadap `SHA256SUMS.txt` (`v2.0.0`).

## Pengaturan Lokal & Verifikasi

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

### Verifikasi Checksum (`v2.0.0`)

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

## Metrik Dasar (`v2.0.0`)

| Metrik | Nilai |
| --- | --- |
| Pembagian dataset | `48` sampel (`33` latih / `15` uji) di `8` kategori pakaian |
| Basis aturan | `81` aturan (`31` empiris: `18` solid + `13` *low-alpha*; `50` terkalibrasi) |
| Contoh perhitungan (`S04`) | `X1=55, X2=120, X3=7, X4=2` → `Z = 69,57` (`Beli Bal`, `R05/R08/R32/R35`) |
| `MAPE` / `RMSE` | `3.51%` / `2.04` |
| Akurasi kategori | `15/15` (`100%`) |

## Struktur Repositori

```text
.
├── app.py                     # UI workbench verifikasi Streamlit
├── sugeno_engine.py           # Mesin Takagi-Sugeno Orde Nol referensi
├── build_v2_release.py        # Membangun ulang artefak aturan & checksum v2.0.0
├── rules_sugeno_v2.json       # Paket aturan 81-rule v2.0.0 yang disematkan
├── test_vectors_v2.json       # Vektor paritas golden (S04–S47 + kasus batas)
├── rule_base_81_v2.csv        # Tabel 81 aturan yang diekspor
├── rule_support_audit.csv     # Audit dukungan data latih per aturan
├── test_predictions_v2.csv    # Output prediksi split uji
├── SHA256SUMS.txt             # Manifes SHA-256 v2.0.0 yang disematkan
├── references/                # Dataset referensi read-only & spesifikasi fuzzy
├── tests/
│   └── test_sugeno_engine.py  # Suite pengujian pytest (9 pengujian)
└── requirements.txt

```

## Ruang Lingkup, Batasan & Privasi

* **Konteks tugas kuliah:** Dibangun sebagai proyek akademik (*Tugas Mata Kuliah Kecerdasan Komputasi*) untuk verifikasi inferensi fuzzy yang transparan.
* **Hanya rekomendasi:** Dikhususkan untuk *restock* pakaian dan bal *thrift* (`pcs` / `pcs/bln`) — tidak mencakup perhitungan keuangan/anggaran, harga pemasok langsung, maupun barang yang mudah rusak.
* **Anonim:** Tidak ada nama bisnis, penanda wilayah, atau data pemasok yang disertakan dalam artefak publik maupun teks UI.

## Penulis & Lisensi

Dikelola oleh **Ahmad Yusron Fadil**.

Dilisensikan di bawah Lisensi MIT
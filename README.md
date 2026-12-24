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
c41979426cc9b25f24869ade84604af6bf0d9fcfa3226071070d595c8e3e7763  rules_sugeno_v2.json
0734ab82dae7a6e04b267e0962ec3cd87c797b68f6e03b30f2eb7d0d0f409148  test_vectors_v2.json
0999091822d7c317a9b33b527a63e4ffffd4dd7a12b3bc18a9d23136811c686e  rule_base_81_v2.csv
86d37001262d0f9b0707aae436febd902a9228bb982d529c55074aefe2fede88  test_predictions_v2.csv
87a6cccccfbeba7926ddca455f69d2ac57e865ecbd5a292bd9bc32aabb69db08  rule_support_audit.csv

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
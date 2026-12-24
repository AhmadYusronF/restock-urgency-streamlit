"""Restock Urgency — Lab Verifikasi (DEC-21 Dir S3: Split Control Workbench).

100% Bahasa Indonesia analytical lab powered by the immutable Zero-Order
Takagi-Sugeno engine (sugeno_engine.py) loading repaired_v2/rules_sugeno_v2.json.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


import streamlit as st

from sugeno_engine import (
    ERR_CHECKSUM_MISMATCH,
    INPUT_BOUNDS,
    LOW_ALPHA_THRESHOLD,
    SugenoEngine,
    evaluate_membership,
    evaluate_split,
    format_id_decimal,
    load_dataset,
    verify_checksums,
)

ROOT = Path(__file__).resolve().parent
REFS = ROOT / "references"
V2_DIR = ROOT
RULES_PATH = V2_DIR / "rules_sugeno_v2.json"
VECTORS_PATH = V2_DIR / "test_vectors_v2.json"
SUMS_PATH = V2_DIR / "SHA256SUMS.txt"

CATEGORY_LABELS_ID: dict[str, str] = {
    "tunda_beli": "Tunda Beli",
    "pertimbangkan": "Pertimbangkan",
    "beli_bal": "Beli Bal",
}

VAR_META_ID: dict[str, dict[str, str]] = {
    "X1": {"label": "Sisa Stok", "unit": "pcs"},
    "X2": {"label": "Barang Terjual", "unit": "pcs/bln"},
    "X3": {"label": "Cuaca, Tren & Permintaan", "unit": "skala 1–10"},
    "X4": {"label": "Momentum Bulan", "unit": "skala 1–3"},
}

TERM_LABELS_ID: dict[str, str] = {
    "sedikit": "Sedikit",
    "sedang": "Sedang",
    "banyak": "Banyak",
    "rendah": "Rendah",
    "tinggi": "Tinggi",
    "sepi": "Sepi",
    "normal": "Normal",
    "ramai": "Ramai",
}

PRESETS: dict[str, dict[str, Any]] = {
    "S04": {"label": "S04", "desc": "Beli Bal", "X1": 55, "X2": 120, "X3": 7, "X4": 2},
    "S09": {"label": "S09", "desc": "Tunda Beli", "X1": 130, "X2": 175, "X3": 4, "X4": 1},
    "S47": {"label": "S47", "desc": "Pertimbangkan", "X1": 94, "X2": 125, "X3": 5, "X4": 2},
}

DEFAULT_INPUTS = {"X1": 55, "X2": 120, "X3": 7, "X4": 2}
DEFAULT_PRESET = "S04"


@st.cache_resource(show_spinner="Memuat mesin inferensi Takagi-Sugeno v2.0.0...")
def _load_resources() -> dict[str, Any]:
    checksum_status = verify_checksums(SUMS_PATH, V2_DIR)
    engine = SugenoEngine.from_json(RULES_PATH)
    dataset = load_dataset(REFS / "dataset_48_anonymized.csv")
    train_rows = [r for r in dataset if r["split"] == "train"]
    test_rows = [r for r in dataset if r["split"] == "test"]
    test_eval = evaluate_split(engine, test_rows)
    return {
        "engine": engine,
        "checksum": checksum_status,
        "dataset": dataset,
        "train_rows": train_rows,
        "test_rows": test_rows,
        "test_eval": test_eval,
    }


def _logo_svg() -> str:
    return """
    <svg width="36" height="36" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg" aria-label="Logo Restock Urgency">
      <rect x="0" y="0" width="16" height="16" rx="4" fill="#252720" stroke="#303229" stroke-width="1"/>
      <rect x="20" y="0" width="16" height="16" rx="4" fill="#B5CC45"/>
      <path d="M28 4.5V11.5M24.5 8H31.5" stroke="#151613" stroke-width="2.2" stroke-linecap="round"/>
      <rect x="0" y="20" width="16" height="16" rx="4" fill="#252720" stroke="#303229" stroke-width="1"/>
      <rect x="20" y="20" width="16" height="16" rx="4" fill="#303229" stroke="#3D4035" stroke-width="1"/>
    </svg>
    """


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Commissioner:wght@400;500;600;700&family=Crimson+Pro:wght@600;700&family=Spline+Sans+Mono:wght@400;500;600&display=swap');

        :root {
            --rail-bg: #151613;
            --rail-surface: #1D1F1A;
            --rail-elevated: #252720;
            --rail-border: #303229;
            --rail-ink: #E5E7DF;
            --rail-muted: #9FA395;
            --lime: #B5CC45;
            --paper-bg: #F6F4EC;
            --paper-alt: #EFEAE0;
            --paper-ink: #1E201B;
            --paper-muted: #505348;
            --paper-border: #D6D2C4;
            --green-ink: #1F5E34;
            --amber: #F5B841;
            --amber-bg: #FFF6E0;
            --amber-ink: #5A3E00;
            --amber-border: #D9A22B;
            --error-bg: #FDECEA;
            --error-ink: #7D1E16;
            --error-border: #D97E75;
        }

        html, body, [class*="css"] {
            font-family: 'Commissioner', system-ui, -apple-system, sans-serif;
            color: var(--paper-ink);
        }

        .stApp {
            background-color: var(--paper-bg);
            color: var(--paper-ink);
        }

        header[data-testid="stHeader"] {
            background-color: var(--paper-bg);
            border-bottom: 1px solid var(--paper-border);
        }

        /* Sticky #151613 dark left control rail */
        section[data-testid="stSidebar"] {
            background-color: var(--rail-bg) !important;
            border-right: 1px solid var(--rail-border);
            color: var(--rail-ink) !important;
        }
        section[data-testid="stSidebar"] > div:first-child {
            background-color: var(--rail-bg) !important;
            padding-top: 1.25rem;
        }
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
            color: var(--rail-ink) !important;
        }
        section[data-testid="stSidebar"] input[type="number"] {
            background-color: var(--rail-elevated) !important;
            color: var(--rail-ink) !important;
            border: 1px solid var(--rail-border) !important;
            font-family: 'Spline Sans Mono', monospace !important;
        }
        section[data-testid="stSidebar"] button[data-testid="stNumberInputStepDown"],
        section[data-testid="stSidebar"] button[data-testid="stNumberInputStepUp"] {
            background-color: var(--rail-surface) !important;
            color: var(--rail-ink) !important;
            border-color: var(--rail-border) !important;
        }
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
            background-color: var(--rail-elevated) !important;
            color: var(--rail-ink) !important;
            border: 1px solid var(--rail-border) !important;
        }

        /* Preset buttons in dark rail */
        section[data-testid="stSidebar"] .stButton > button {
            background-color: var(--rail-surface) !important;
            color: var(--rail-ink) !important;
            border: 1px solid var(--rail-border) !important;
            border-radius: 10px !important;
            font-family: 'Spline Sans Mono', monospace !important;
            font-weight: 600 !important;
            padding: 0.45rem 0.4rem !important;
            transition: background-color 120ms cubic-bezier(0.2, 0, 0, 1);
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            border-color: var(--lime) !important;
            color: var(--lime) !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background-color: var(--lime) !important;
            color: #151613 !important;
            border-color: var(--lime) !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {
            color: #151613 !important;
        }

        /* Editorial typography & hairline blocks */
        .ru-serif {
            font-family: 'Crimson Pro', Georgia, serif;
            color: var(--paper-ink);
        }
        .ru-mono {
            font-family: 'Spline Sans Mono', monospace;
            font-variant-numeric: tabular-nums;
        }
        .ru-hairline {
            border-top: 1px solid var(--paper-border);
            margin: 1.25rem 0;
        }
        .ru-hero-grid {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: flex-end;
            gap: 1rem;
            padding: 0.75rem 0 1.25rem 0;
            border-bottom: 1px solid var(--paper-border);
            margin-bottom: 1.25rem;
        }
        .ru-score {
            font-family: 'Crimson Pro', Georgia, serif;
            font-size: 56px;
            font-weight: 700;
            line-height: 1;
            letter-spacing: -0.02em;
            color: var(--paper-ink);
        }
        .ru-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            border: 1px solid transparent;
        }
        .ru-badge-beli {
            background: #E4EFE6;
            color: #1F5E34;
            border-color: #A8C9B1;
        }
        .ru-badge-pertimbangkan {
            background: #EFEAE0;
            color: #4A4431;
            border-color: #C7BEA9;
        }
        .ru-badge-tunda {
            background: #F4E8E6;
            color: #7D2A21;
            border-color: #D8B4AE;
        }
        .ru-banner-amber {
            background: var(--amber-bg);
            color: var(--amber-ink);
            border: 1px solid var(--amber-border);
            border-left: 4px solid #C88C12;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            margin: 0.75rem 0 1rem 0;
            font-size: 0.92rem;
        }
        .ru-banner-error {
            background: var(--error-bg);
            color: var(--error-ink);
            border: 1px solid var(--error-border);
            border-left: 4px solid #B33125;
            border-radius: 10px;
            padding: 0.85rem 1rem;
            margin: 0.75rem 0 1rem 0;
            font-size: 0.92rem;
        }
        .ru-banner-info {
            background: var(--paper-alt);
            color: var(--paper-ink);
            border: 1px solid var(--paper-border);
            border-left: 4px solid var(--green-ink);
            border-radius: 10px;
            padding: 0.75rem 1rem;
            margin: 0.75rem 0 1rem 0;
            font-size: 0.92rem;
        }
        .ru-kpi-row {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 0.75rem;
            margin: 0.75rem 0 1.25rem 0;
        }
        .ru-kpi {
            border: 1px solid var(--paper-border);
            border-radius: 10px;
            padding: 0.85rem 1rem;
            background: #FAF8F2;
        }
        .ru-kpi-label {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--paper-muted);
            font-weight: 600;
        }
        .ru-kpi-val {
            font-family: 'Spline Sans Mono', monospace;
            font-size: 1.5rem;
            font-weight: 600;
            color: var(--paper-ink);
            margin-top: 0.25rem;
        }
        .ru-kpi-val-green {
            color: var(--green-ink);
        }
        .ru-panel {
            border: 1px solid var(--paper-border);
            border-radius: 12px;
            background: #FAF8F2;
            padding: 1rem;
            margin-bottom: 1rem;
        }
        .ru-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.86rem;
        }
        .ru-table th {
            text-align: left;
            padding: 0.55rem 0.65rem;
            border-bottom: 1px solid #BDB8A8;
            color: var(--paper-muted);
            font-size: 0.74rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-weight: 600;
        }
        .ru-table td {
            padding: 0.5rem 0.65rem;
            border-bottom: 1px solid var(--paper-border);
            color: var(--paper-ink);
            vertical-align: middle;
        }
        .ru-table tr:last-child td {
            border-bottom: none;
        }
        .ru-brand {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            margin-bottom: 1rem;
            padding-bottom: 0.85rem;
            border-bottom: 1px solid #303229;
        }
        .ru-brand-name {
            font-family: 'Crimson Pro', Georgia, serif;
            font-size: 1.25rem;
            font-weight: 700;
            color: #E5E7DF;
            line-height: 1.1;
        }
        .ru-brand-sub {
            font-size: 0.72rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #B5CC45;
            font-weight: 600;
            margin-top: 0.15rem;
        }
        /* Tabs styling on bone-white canvas */
        div[data-testid="stTabs"] button[role="tab"] {
            color: #505348;
            font-weight: 600;
            font-size: 0.9rem;
        }
        div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: #1F5E34;
            border-bottom-color: #1F5E34;
        }
        @media (prefers-reduced-motion: reduce) {
            * { transition: none !important; animation: none !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _category_badge_html(category_id: str) -> str:
    label = CATEGORY_LABELS_ID[category_id]
    if category_id == "beli_bal":
        return f'<span class="ru-badge ru-badge-beli">&#9650; {label}</span>'
    if category_id == "pertimbangkan":
        return f'<span class="ru-badge ru-badge-pertimbangkan">&#9670; {label}</span>'
    return f'<span class="ru-badge ru-badge-tunda">&#9660; {label}</span>'


def _svg_cutoff_ruler(score: float, category_id: str) -> str:
    w, h = 760, 108
    pad_l, pad_r = 28, 28
    track_w = w - pad_l - pad_r
    x_pos = lambda v: pad_l + (max(0.0, min(100.0, v)) / 100.0) * track_w
    x35 = x_pos(35)
    x65 = x_pos(65)
    xv = x_pos(score)
    marker_color = "#1F5E34" if category_id == "beli_bal" else "#4A4431" if category_id == "pertimbangkan" else "#7D2A21"
    score_id = format_id_decimal(score, 2)
    return f"""
    <svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Penggaris ambang keputusan 0 sampai 100">
      <rect x="{pad_l}" y="38" width="{x35 - pad_l:.1f}" height="16" rx="4" fill="#EFE0DE" stroke="#D8B4AE" stroke-width="1"/>
      <rect x="{x35:.1f}" y="38" width="{x65 - x35:.1f}" height="16" fill="#EFEAE0" stroke="#C7BEA9" stroke-width="1"/>
      <rect x="{x65:.1f}" y="38" width="{x_pos(100) - x65:.1f}" height="16" rx="4" fill="#DCEBE0" stroke="#A8C9B1" stroke-width="1"/>
      <text x="{(pad_l + x35)/2:.1f}" y="28" text-anchor="middle" font-size="11" font-family="Commissioner, sans-serif" font-weight="600" fill="#7D2A21">Tunda Beli</text>
      <text x="{(x35 + x65)/2:.1f}" y="28" text-anchor="middle" font-size="11" font-family="Commissioner, sans-serif" font-weight="600" fill="#4A4431">Pertimbangkan</text>
      <text x="{(x65 + x_pos(100))/2:.1f}" y="28" text-anchor="middle" font-size="11" font-family="Commissioner, sans-serif" font-weight="600" fill="#1F5E34">Beli Bal</text>
      <!-- Cutoff ticks at 35 and 65 -->
      <line x1="{x35:.1f}" y1="32" x2="{x35:.1f}" y2="62" stroke="#1E201B" stroke-width="1.5" stroke-dasharray="3 2"/>
      <line x1="{x65:.1f}" y1="32" x2="{x65:.1f}" y2="62" stroke="#1E201B" stroke-width="1.5" stroke-dasharray="3 2"/>
      <text x="{pad_l}" y="76" text-anchor="start" font-size="11" font-family="Spline Sans Mono, monospace" fill="#505348">0</text>
      <text x="{x35:.1f}" y="76" text-anchor="middle" font-size="11" font-family="Spline Sans Mono, monospace" font-weight="600" fill="#1E201B">35</text>
      <text x="{x65:.1f}" y="76" text-anchor="middle" font-size="11" font-family="Spline Sans Mono, monospace" font-weight="600" fill="#1E201B">65</text>
      <text x="{x_pos(100):.1f}" y="76" text-anchor="end" font-size="11" font-family="Spline Sans Mono, monospace" fill="#505348">100</text>
      <!-- Active marker -->
      <line x1="{xv:.1f}" y1="33" x2="{xv:.1f}" y2="59" stroke="{marker_color}" stroke-width="3"/>
      <circle cx="{xv:.1f}" cy="46" r="6.5" fill="{marker_color}" stroke="#F6F4EC" stroke-width="2"/>
      <rect x="{max(pad_l, min(w - pad_r - 70, xv - 35)):.1f}" y="82" width="70" height="20" rx="5" fill="{marker_color}"/>
      <text x="{max(pad_l + 35, min(w - pad_r - 35, xv)):.1f}" y="96" text-anchor="middle" font-size="11" font-family="Spline Sans Mono, monospace" font-weight="600" fill="#F6F4EC">Z = {score_id}</text>
    </svg>
    """


def _svg_membership_plot(var_id: str, var_spec: dict[str, Any], current_x: int, mus: dict[str, float]) -> str:
    w, h = 340, 150
    pl, pr, pt, pb = 34, 16, 18, 28
    lo, hi = var_spec["universe"]
    pw, ph = w - pl - pr, h - pt - pb
    xp = lambda v: pl + ((v - lo) / (hi - lo)) * pw
    yp = lambda m: pt + (1.0 - m) * ph

    palette = ["#7D2A21", "#6D654E", "#1F5E34"]
    steps = 120
    paths = []
    dots = []
    legend = []
    for idx, (term, s_spec) in enumerate(var_spec["linguistic_sets"].items()):
        color = palette[idx % len(palette)]
        pts = []
        for i in range(steps + 1):
            xv = lo + (hi - lo) * (i / steps)
            yv = evaluate_membership(s_spec, xv)
            pts.append(f"{xp(xv):.1f},{yp(yv):.1f}")
        paths.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{" ".join(pts)}"/>')
        cur_mu = mus[term]
        if cur_mu > 0:
            dots.append(
                f'<circle cx="{xp(current_x):.1f}" cy="{yp(cur_mu):.1f}" r="4.5" fill="{color}" stroke="#F6F4EC" stroke-width="1.5"/>'
            )
        label_id = TERM_LABELS_ID[term]
        legend.append(f"{label_id}: {format_id_decimal(cur_mu, 2)}")

    meta = VAR_META_ID[var_id]
    return f"""
    <div class="ru-panel" style="padding:0.75rem 0.85rem;">
      <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:0.35rem;">
        <span style="font-weight:600;font-size:0.86rem;color:#1E201B;">{var_id} · {meta['label']}</span>
        <span class="ru-mono" style="font-size:0.78rem;color:#1F5E34;font-weight:600;">x = {current_x} {meta['unit']}</span>
      </div>
      <svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Kurva keanggotaan {var_id}">
        <line x1="{pl}" y1="{yp(0):.1f}" x2="{w-pr}" y2="{yp(0):.1f}" stroke="#C7C2B2" stroke-width="1"/>
        <line x1="{pl}" y1="{yp(0.5):.1f}" x2="{w-pr}" y2="{yp(0.5):.1f}" stroke="#DDD9CA" stroke-width="1" stroke-dasharray="3 3"/>
        <line x1="{pl}" y1="{yp(1):.1f}" x2="{w-pr}" y2="{yp(1):.1f}" stroke="#DDD9CA" stroke-width="1" stroke-dasharray="3 3"/>
        <line x1="{xp(current_x):.1f}" y1="{pt}" x2="{xp(current_x):.1f}" y2="{yp(0):.1f}" stroke="#1E201B" stroke-width="1.2" stroke-dasharray="3 2"/>
        {''.join(paths)}
        {''.join(dots)}
        <text x="{pl-6}" y="{yp(0)+4:.1f}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">0</text>
        <text x="{pl-6}" y="{yp(1)+4:.1f}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">1</text>
        <text x="{pl}" y="{h-8}" text-anchor="start" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">{lo}</text>
        <text x="{w-pr}" y="{h-8}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">{hi}</text>
      </svg>
      <div class="ru-mono" style="font-size:0.72rem;color:#505348;margin-top:0.2rem;">{' &nbsp;·&nbsp; '.join(legend)}</div>
    </div>
    """


def _svg_fired_rules_bar(triggered_rules: list[Any]) -> str:
    row_h = 34
    top_pad = 12
    h = top_pad + max(1, len(triggered_rules)) * row_h + 10
    w = 720
    bar_x = 120
    bar_max_w = 340
    lines = []
    for i, tr in enumerate(triggered_rules):
        y = top_pad + i * row_h
        bw = max(4.0, min(1.0, tr.alpha) * bar_max_w)
        bar_color = "#1F5E34" if tr.z_i > 65 else "#6D654E" if tr.z_i >= 35 else "#7D2A21"
        flag_label = "empiris" if tr.source_flag == "empirical" else "kalibrasi"
        alpha_txt = format_id_decimal(tr.alpha, 4)
        z_txt = format_id_decimal(tr.z_i, 2)
        lines.append(
            f'<text x="8" y="{y+18}" font-size="12" font-family="Spline Sans Mono, monospace" font-weight="600" fill="#1E201B">{tr.rule_id}</text>'
            f'<text x="52" y="{y+18}" font-size="10" font-family="Commissioner, sans-serif" fill="#505348">({flag_label})</text>'
            f'<rect x="{bar_x}" y="{y+5}" width="{bar_max_w}" height="18" rx="4" fill="#EFEAE0" stroke="#D6D2C4" stroke-width="1"/>'
            f'<rect x="{bar_x}" y="{y+5}" width="{bw:.1f}" height="18" rx="4" fill="{bar_color}"/>'
            f'<text x="{bar_x + bar_max_w + 14}" y="{y+18}" font-size="11.5" font-family="Spline Sans Mono, monospace" fill="#1E201B">α = {alpha_txt}  |  z = {z_txt}</text>'
        )
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Grafik batang aturan aktif">{"".join(lines)}</svg>'


def _svg_81_rule_map(rules: list[dict[str, Any]]) -> str:
    cols = 9
    cell_w, cell_h, gap = 74, 44, 6
    pad = 8
    w = pad * 2 + cols * cell_w + (cols - 1) * gap
    h = pad * 2 + 9 * cell_h + 8 * gap
    cells = []
    for idx, r in enumerate(rules):
        col = idx % cols
        row = idx // cols
        x = pad + col * (cell_w + gap)
        y = pad + row * (cell_h + gap)
        sa = r.get("sum_alpha_train")
        flag = r.get("source_flag")
        if flag == "empirical" and sa is not None and sa < LOW_ALPHA_THRESHOLD:
            fill, stroke, ink, tag = "#FFF6E0", "#D9A22B", "#5A3E00", "rendah"
        elif flag == "empirical":
            fill, stroke, ink, tag = "#DCEBE0", "#1F5E34", "#153F23", "solid"
        else:
            fill, stroke, ink, tag = "#F2EFE6", "#D6D2C4", "#66685E", "kalib."
        sa_str = format_id_decimal(sa, 3) if sa is not None else "—"
        z_str = format_id_decimal(r["z_i"], 1)
        tooltip = html.escape(
            f"{r['rule_id']} ({flag}) | X1={r['antecedents']['X1']}, X2={r['antecedents']['X2']}, "
            f"X3={r['antecedents']['X3']}, X4={r['antecedents']['X4']} | Σα={sa_str} | z={z_str}"
        )
        cells.append(
            f'<g><title>{tooltip}</title>'
            f'<rect x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
            f'<text x="{x+7}" y="{y+16}" font-size="11" font-family="Spline Sans Mono, monospace" font-weight="600" fill="{ink}">{r["rule_id"]}</text>'
            f'<text x="{x+cell_w-6}" y="{y+15}" text-anchor="end" font-size="8.5" font-family="Commissioner, sans-serif" font-weight="600" fill="{ink}">{tag}</text>'
            f'<text x="{x+7}" y="{y+33}" font-size="9.5" font-family="Spline Sans Mono, monospace" fill="{ink}">z={z_str}</text>'
            f'</g>'
        )
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Peta cakupan 81 aturan">{"".join(cells)}</svg>'


def _svg_sensitivity_x2(points: list[dict[str, Any]], current_x2: int) -> str:
    w, h = 760, 260
    pl, pr, pt, pb = 48, 22, 22, 38
    pw, ph = w - pl - pr, h - pt - pb
    xp = lambda x2: pl + (x2 / 600.0) * pw
    yp = lambda z: pt + (1.0 - (z / 100.0)) * ph

    poly = " ".join(f"{xp(p['X2']):.1f},{yp(p['z_score']):.1f}" for p in points)
    cur_pt = min(points, key=lambda p: abs(p["X2"] - current_x2))
    x_cur, y_cur = xp(cur_pt["X2"]), yp(cur_pt["z_score"])
    return f"""
    <svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Kurva sensitivitas X2 terhadap skor urgensi">
      <rect x="{pl}" y="{yp(100):.1f}" width="{pw}" height="{yp(65)-yp(100):.1f}" fill="#DCEBE0" opacity="0.45"/>
      <rect x="{pl}" y="{yp(65):.1f}" width="{pw}" height="{yp(35)-yp(65):.1f}" fill="#EFEAE0" opacity="0.55"/>
      <rect x="{pl}" y="{yp(35):.1f}" width="{pw}" height="{yp(0)-yp(35):.1f}" fill="#EFE0DE" opacity="0.45"/>
      <line x1="{pl}" y1="{yp(65):.1f}" x2="{w-pr}" y2="{yp(65):.1f}" stroke="#1F5E34" stroke-width="1.2" stroke-dasharray="5 3"/>
      <line x1="{pl}" y1="{yp(35):.1f}" x2="{w-pr}" y2="{yp(35):.1f}" stroke="#7D2A21" stroke-width="1.2" stroke-dasharray="5 3"/>
      <text x="{w-pr-4}" y="{yp(65)-5:.1f}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#1F5E34">65 · Beli Bal</text>
      <text x="{w-pr-4}" y="{yp(35)-5:.1f}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#7D2A21">35 · Tunda Beli</text>
      <polyline fill="none" stroke="#1E201B" stroke-width="2.5" points="{poly}"/>
      <line x1="{x_cur:.1f}" y1="{pt}" x2="{x_cur:.1f}" y2="{yp(0):.1f}" stroke="#1F5E34" stroke-width="1.2" stroke-dasharray="3 2"/>
      <circle cx="{x_cur:.1f}" cy="{y_cur:.1f}" r="5.5" fill="#1F5E34" stroke="#F6F4EC" stroke-width="2"/>
      <text x="{pl-8}" y="{yp(0)+4:.1f}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">0</text>
      <text x="{pl-8}" y="{yp(50)+4:.1f}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">50</text>
      <text x="{pl-8}" y="{yp(100)+4:.1f}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">100</text>
      <text x="{pl}" y="{h-12}" text-anchor="start" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">0</text>
      <text x="{xp(150):.1f}" y="{h-12}" text-anchor="middle" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">150</text>
      <text x="{xp(300):.1f}" y="{h-12}" text-anchor="middle" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">300</text>
      <text x="{xp(450):.1f}" y="{h-12}" text-anchor="middle" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">450</text>
      <text x="{xp(600):.1f}" y="{h-12}" text-anchor="end" font-size="10" font-family="Spline Sans Mono, monospace" fill="#505348">600 pcs/bln</text>
    </svg>
    """


def _init_state() -> None:
    if "active_preset" not in st.session_state:
        st.session_state.active_preset = DEFAULT_PRESET
    for k, v in DEFAULT_INPUTS.items():
        if f"in_{k}" not in st.session_state:
            st.session_state[f"in_{k}"] = v


def _apply_preset(pid: str) -> None:
    p = PRESETS[pid]
    st.session_state.active_preset = pid
    for k in ("X1", "X2", "X3", "X4"):
        st.session_state[f"in_{k}"] = p[k]


def _clear_preset() -> None:
    st.session_state.active_preset = "custom"


def main() -> None:
    st.set_page_config(
        page_title="Restock Urgency — Lab Verifikasi",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _inject_styles()
    _init_state()

    res_bundle = _load_resources()
    engine: SugenoEngine = res_bundle["engine"]
    checksum = res_bundle["checksum"]
    test_eval = res_bundle["test_eval"]
    cm = engine.rule_pack["coverage_metadata"]

    # --- Sticky dark left control rail (#151613) ---
    with st.sidebar:
        st.markdown(
            '<div class="ru-brand">'
            f'{_logo_svg().strip()}'
            '<div>'
            '<div class="ru-brand-name">Restock Urgency</div>'
            '<div class="ru-brand-sub">Lab Verifikasi · v2.0.0</div>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div style="font-size:0.74rem;letter-spacing:0.08em;text-transform:uppercase;color:#9FA395;font-weight:600;margin-bottom:0.4rem;">Preset Kasus Uji</div>',
            unsafe_allow_html=True,
        )
        pcols = st.columns(3)
        for col, pid in zip(pcols, ("S04", "S09", "S47")):
            with col:
                is_active = st.session_state.active_preset == pid
                st.button(
                    pid,
                    key=f"preset_{pid}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                    help=f"Muat preset {pid} ({PRESETS[pid]['desc']})",
                    on_click=_apply_preset,
                    args=(pid,),
                )

        st.markdown(
            '<div style="height:1px;background:#303229;margin:1rem 0;"></div>'
            '<div style="font-size:0.74rem;letter-spacing:0.08em;text-transform:uppercase;color:#9FA395;font-weight:600;margin-bottom:0.5rem;">Input Bilangan Bulat</div>',
            unsafe_allow_html=True,
        )

        x1 = st.number_input(
            "X1 · Sisa Stok (pcs)",
            min_value=INPUT_BOUNDS["X1"][0],
            max_value=INPUT_BOUNDS["X1"][1],
            step=1,
            key="in_X1",
            on_change=_clear_preset,
        )
        x2 = st.number_input(
            "X2 · Barang Terjual (pcs/bln)",
            min_value=INPUT_BOUNDS["X2"][0],
            max_value=INPUT_BOUNDS["X2"][1],
            step=1,
            key="in_X2",
            on_change=_clear_preset,
        )
        x3 = st.number_input(
            "X3 · Cuaca, Tren & Permintaan (1–10)",
            min_value=INPUT_BOUNDS["X3"][0],
            max_value=INPUT_BOUNDS["X3"][1],
            step=1,
            key="in_X3",
            on_change=_clear_preset,
        )
        x4 = st.number_input(
            "X4 · Momentum Bulan (1–3)",
            min_value=INPUT_BOUNDS["X4"][0],
            max_value=INPUT_BOUNDS["X4"][1],
            step=1,
            key="in_X4",
            on_change=_clear_preset,
        )

        st.button(
            "Reset ke S04",
            use_container_width=True,
            on_click=_apply_preset,
            args=("S04",),
        )

        checksum_detail = ""
        if not checksum["ok"]:
            checksum_detail = (
                '<div>Integritas: <span class="ru-mono" style="color:#FF897D;font-weight:600;">'
                f'{html.escape(ERR_CHECKSUM_MISMATCH)}</span></div>'
            )
        st.markdown(
            '<div style="height:1px;background:#303229;margin:1rem 0;"></div>'
            '<div style="font-size:0.75rem;color:#9FA395;line-height:1.5;">'
            '<div>Paket aturan: <span class="ru-mono" style="color:#E5E7DF;">rules_sugeno_v2.json</span></div>'
            f'{checksum_detail}'
            '<div style="margin-top:0.5rem;">Cakupan domain: pakaian/thrift.</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    inputs = {"X1": int(x1), "X2": int(x2), "X3": int(x3), "X4": int(x4)}
    result = engine.infer(inputs)

    # --- Header & Hero ---
    if not checksum["ok"]:
        st.markdown(
            f'<div class="ru-banner-error"><strong>{ERR_CHECKSUM_MISMATCH}:</strong> '
            f'Integritas berkas paket aturan gagal diverifikasi ({html.escape("; ".join(checksum["mismatches"]))}).</div>',
            unsafe_allow_html=True,
        )

    if not result.ok:
        st.markdown(
            f'<div class="ru-banner-error"><strong>{result.error_code}:</strong> '
            f'{html.escape(result.error_message or "")}</div>',
            unsafe_allow_html=True,
        )
        return

    assert result.z_score is not None and result.category_id is not None
    score_id = format_id_decimal(result.z_score, 2)
    sum_alpha_id = format_id_decimal(result.sum_alpha, 4)
    preset_tag = st.session_state.active_preset if st.session_state.active_preset in PRESETS else "Kustom"

    st.markdown(
        f"""
        <div class="ru-hero-grid">
          <div>
            <div style="font-size:0.74rem;letter-spacing:0.08em;text-transform:uppercase;color:#505348;font-weight:600;">
              Takagi-Sugeno Orde-0 · Kasus {preset_tag} · Paket {engine.release_tag}
            </div>
            <div class="ru-serif" style="font-size:2rem;font-weight:700;line-height:1.15;margin-top:0.2rem;">
              Skor Urgensi Restok
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:1rem;">
            <span class="ru-score">{score_id}</span>
            <div style="display:flex;flex-direction:column;gap:0.35rem;align-items:flex-start;">
              {_category_badge_html(result.category_id)}
              <span class="ru-mono" style="font-size:0.8rem;color:#505348;">Σα = {sum_alpha_id} &nbsp;·&nbsp; {len(result.triggered_rules)} aturan aktif</span>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if result.is_low_alpha:
        st.markdown(
            f'<div class="ru-banner-amber"><strong>&#9888; Peringatan Dukungan Rendah (Σα &lt; 0,5):</strong> '
            f'Total derajat aktivasi saat ini adalah <span class="ru-mono">{sum_alpha_id}</span>. '
            f'Gunakan skor sebagai indikasi awal dan tinjau aturan aktif di bawah.</div>',
            unsafe_allow_html=True,
        )

    tabs = st.tabs(
        [
            "Jejak Inferensi",
            "Cakupan & Evaluasi (33:15)",
            "Sensitivitas X2 (Read-Only)",
            "Ekspor & Transparansi",
        ]
    )

    # --- TAB 1: Jejak Inferensi ---
    with tabs[0]:
        st.markdown(
                '<div class="ru-panel">'
                '<div style="font-size:0.8rem;font-weight:600;color:#505348;text-transform:uppercase;'
                'letter-spacing:0.05em;margin-bottom:0.25rem;">'
                'Penggaris Ambang Keputusan (0–100) · Titik Potong 35 &amp; 65'
                '</div>'
                f'{_svg_cutoff_ruler(result.z_score, result.category_id)}'
                '</div>',
                unsafe_allow_html=True,
            )

        st.markdown('<div class="ru-serif" style="font-size:1.3rem;font-weight:600;margin:0.75rem 0 0.5rem 0;">Kurva Keanggotaan Aktif (X1–X4)</div>', unsafe_allow_html=True)
        mc1, mc2 = st.columns(2)
        with mc1:
            st.markdown(
                _svg_membership_plot("X1", engine.rule_pack["variables"]["X1"], inputs["X1"], result.memberships["X1"]),
                unsafe_allow_html=True,
            )
            st.markdown(
                _svg_membership_plot("X3", engine.rule_pack["variables"]["X3"], inputs["X3"], result.memberships["X3"]),
                unsafe_allow_html=True,
            )
        with mc2:
            st.markdown(
                _svg_membership_plot("X2", engine.rule_pack["variables"]["X2"], inputs["X2"], result.memberships["X2"]),
                unsafe_allow_html=True,
            )
            st.markdown(
                _svg_membership_plot("X4", engine.rule_pack["variables"]["X4"], inputs["X4"], result.memberships["X4"]),
                unsafe_allow_html=True,
            )

        st.markdown('<div class="ru-serif" style="font-size:1.3rem;font-weight:600;margin:0.75rem 0 0.5rem 0;">Aturan Aktif &amp; Kontribusi Defuzzifikasi</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="ru-panel">{_svg_fired_rules_bar(result.triggered_rules)}</div>',
            unsafe_allow_html=True,
        )

        rows_html = []
        for tr in result.triggered_rules:
            flag_id = "Empiris" if tr.source_flag == "empirical" else "Kalibrasi"
            rows_html.append(
                f"<tr>"
                f"<td class='ru-mono'><strong>{tr.rule_id}</strong></td>"
                f"<td>{flag_id}</td>"
                f"<td class='ru-mono'>{format_id_decimal(tr.alpha, 4)}</td>"
                f"<td class='ru-mono'>{format_id_decimal(tr.z_i, 2)}</td>"
                f"<td class='ru-mono'>{format_id_decimal(tr.contribution, 4)}</td>"
                f"</tr>"
            )
        num_sum = sum(tr.contribution for tr in result.triggered_rules)
        st.markdown(
            f"""
            <div class="ru-panel">
              <table class="ru-table">
                <thead>
                  <tr><th>ID Aturan</th><th>Sumber</th><th>αᵢ (MIN)</th><th>zᵢ</th><th>αᵢ × zᵢ</th></tr>
                </thead>
                <tbody>{''.join(rows_html)}</tbody>
              </table>
              <div class="ru-mono" style="margin-top:0.75rem;padding-top:0.65rem;border-top:1px solid #D6D2C4;font-size:0.84rem;color:#1E201B;">
                Z = Σ(αᵢ × zᵢ) / Σα = {format_id_decimal(num_sum, 4)} / {sum_alpha_id} = <strong>{score_id}</strong>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- TAB 2: Cakupan & Evaluasi (33:15) ---
    with tabs[1]:
        mape_id = format_id_decimal(test_eval["mape"], 2)
        rmse_id = format_id_decimal(test_eval["rmse"], 2)
        mae_id = format_id_decimal(test_eval["mae"], 2)

        st.markdown(
            f"""
            <div class="ru-kpi-row">
              <div class="ru-kpi">
                <div class="ru-kpi-label">MAPE (Uji n=15)</div>
                <div class="ru-kpi-val ru-kpi-val-green">{mape_id}%</div>
              </div>
              <div class="ru-kpi">
                <div class="ru-kpi-label">RMSE (Uji n=15)</div>
                <div class="ru-kpi-val">{rmse_id}</div>
              </div>
              <div class="ru-kpi">
                <div class="ru-kpi-label">MAE (Uji n=15)</div>
                <div class="ru-kpi-val">{mae_id}</div>
              </div>
              <div class="ru-kpi">
                <div class="ru-kpi-label">Akurasi Kategori</div>
                <div class="ru-kpi-val ru-kpi-val-green">{test_eval['category_hits']}/15</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="ru-banner-info">
              <strong>Cakupan 81 Aturan (Rekonstruksi v2.0.0 · Bagian 3.6.2):</strong>
              Dari 81 aturan, <strong>{cm['empirical_flag_rules']} aturan empiris/terpicu</strong> pada data latih (n=33):
              <strong>{cm['solid_triggered_rules_train']} solid</strong> (Σα ≥ 0,5) dan
              <strong>{cm['low_alpha_rules_train']} dukungan rendah</strong> (Σα &lt; 0,5), sedangkan
              <strong>{cm['calibrated_flag_rules']} aturan kalibrasi</strong> (tidak terpicu, rumus 56 + w₁ + w₂ + w₃ + w₄).
              <em>Catatan audit: berkas lama v1 hanya menandai 10 aturan sebagai <code>empirical</code>.</em>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div style="display:flex;flex-wrap:wrap;gap:1rem;font-size:0.82rem;margin-bottom:0.5rem;color:#1E201B;">
              <span><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#DCEBE0;border:1px solid #1F5E34;vertical-align:middle;margin-right:4px;"></span><strong>18</strong> Empiris solid (Σα ≥ 0,5)</span>
              <span><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#FFF6E0;border:1px solid #D9A22B;vertical-align:middle;margin-right:4px;"></span><strong>13</strong> Empiris rendah (Σα &lt; 0,5)</span>
              <span><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#F2EFE6;border:1px solid #D6D2C4;vertical-align:middle;margin-right:4px;"></span><strong>50</strong> Kalibrasi (tak terpicu)</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="ru-panel" style="padding:0.75rem;">{_svg_81_rule_map(engine.rules)}</div>',
            unsafe_allow_html=True,
        )

        eval_rows = []
        for p in test_eval["predictions"]:
            pred_label = CATEGORY_LABELS_ID[p["predicted_category_id"]]
            act_label = CATEGORY_LABELS_ID[p["actual_category_id"]]
            match_txt = "Cocok" if p["category_match"] else "Beda"
            eval_rows.append(
                f"<tr>"
                f"<td class='ru-mono'><strong>{p['id']}</strong></td>"
                f"<td class='ru-mono'>{int(p['y_actual'])}</td>"
                f"<td class='ru-mono'>{format_id_decimal(p['z_pred_rounded'], 2)}</td>"
                f"<td class='ru-mono'>{format_id_decimal(p['abs_error'], 2)}</td>"
                f"<td class='ru-mono'>{format_id_decimal(p['pct_error'], 2)}%</td>"
                f"<td>{pred_label}</td>"
                f"<td>{act_label}</td>"
                f"<td style='color:#1F5E34;font-weight:600;'>{match_txt}</td>"
                f"</tr>"
            )
        st.markdown(
            f"""
            <div class="ru-panel">
              <div class="ru-serif" style="font-size:1.2rem;font-weight:600;margin-bottom:0.5rem;">Evaluasi Lengkap 15 Data Uji (S04–S47)</div>
              <table class="ru-table">
                <thead>
                  <tr><th>ID</th><th>Aktual</th><th>Prediksi</th><th>|Galat|</th><th>% Galat</th><th>Kat. Prediksi</th><th>Kat. Aktual</th><th>Status</th></tr>
                </thead>
                <tbody>{''.join(eval_rows)}</tbody>
              </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- TAB 3: Sensitivitas X2 (Read-Only) ---
    with tabs[2]:
        st.markdown(
            '<div class="ru-banner-info"><strong>Mode Baca-Saja (Read-Only · THR-05):</strong> '
            'Sapuan kurva X2 berjalan sementara di memori tanpa pernah mengubah berkas <code>rules_sugeno_v2.json</code>.</div>',
            unsafe_allow_html=True,
        )
        sweep_pts = engine.sweep_x2(inputs, step=10)
        z_min = min(p["z_score"] for p in sweep_pts)
        z_max = max(p["z_score"] for p in sweep_pts)
        st.markdown(
            '<div class="ru-panel">'
            '<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;margin-bottom:0.5rem;">'
            f'<span style="font-weight:600;font-size:0.9rem;">Sapuan X2 (0–600 pcs/bln) dengan X1={inputs["X1"]}, X3={inputs["X3"]}, X4={inputs["X4"]}</span>'
            f'<span class="ru-mono" style="font-size:0.82rem;color:#505348;">Rentang Z: {format_id_decimal(z_min, 2)} – {format_id_decimal(z_max, 2)} (Δ = {format_id_decimal(z_max - z_min, 2)})</span>'
            '</div>'
            f'{_svg_sensitivity_x2(sweep_pts, inputs["X2"])}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="ru-panel">
              <div class="ru-serif" style="font-size:1.15rem;font-weight:600;margin-bottom:0.35rem;">Cakupan Domain</div>
              <p style="margin:0;font-size:0.9rem;color:#1E201B;line-height:1.55;">
                Model ini dirancang khusus untuk <strong>restok pakaian / thrift bal</strong>
                dengan satuan <code>pcs</code> dan <code>pcs/bln</code>
                Bobot <code>w2 = 4</code> (~12% dari bobot maksimum <code>34</code>) bertindak sebagai penyesuai halus
                agar perbedaan volume alami antar kategori (misalnya kategori bervolume tinggi <code>CAT_05</code>)
                tidak mendominasi keputusan kategori lain.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- TAB 4: Ekspor & Transparansi ---
    with tabs[3]:
        if not checksum["ok"]:
            st.markdown(
                f'<div class="ru-banner-error"><strong>{ERR_CHECKSUM_MISMATCH}:</strong> '
                f'Integritas berkas gagal diverifikasi ({html.escape("; ".join(checksum["mismatches"]))}).</div>',
                unsafe_allow_html=True,
            )
        st.markdown(
            '<div class="ru-banner-amber"><strong>Indikator Dukungan Rendah (Σα &lt; 0,5):</strong> '
            'Badge kuning/amber selalu muncul di aplikasi apabila total derajat aktivasi aturan berada di bawah <code>0,5</code> '
            '(terdapat <strong>13 aturan</strong> dengan Σα &lt; 0,5 pada data latih).</div>',
            unsafe_allow_html=True,
        )

        st.markdown('<div class="ru-serif" style="font-size:1.25rem;font-weight:600;margin:0.75rem 0 0.5rem 0;">Unduh Artefak Baca-Saja (v2.0.0)</div>', unsafe_allow_html=True)
        dl_files = [
            ("rules_sugeno_v2.json", "application/json"),
            ("test_vectors_v2.json", "application/json"),
            ("rule_base_81_v2.csv", "text/csv"),
            ("test_predictions_v2.csv", "text/csv"),
            ("rule_support_audit.csv", "text/csv"),
            ("SHA256SUMS.txt", "text/plain"),
        ]
        dcols = st.columns(3)
        for i, (fname, mime) in enumerate(dl_files):
            fpath = V2_DIR / fname
            if fpath.exists():
                with dcols[i % 3]:
                    st.download_button(
                        label=f"Unduh {fname}",
                        data=fpath.read_bytes(),
                        file_name=fname,
                        mime=mime,
                        use_container_width=True,
                    )

        sums_text = SUMS_PATH.read_text(encoding="utf-8") if SUMS_PATH.exists() else "Manifes tidak ditemukan."
        st.markdown(
            f'<div class="ru-panel"><div style="font-size:0.78rem;font-weight:600;color:#505348;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:0.4rem;">Isi SHA256SUMS.txt</div>'
            f'<pre class="ru-mono" style="margin:0;font-size:0.78rem;white-space:pre-wrap;color:#1E201B;">{html.escape(sums_text)}</pre></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="ru-panel">
              <div class="ru-serif" style="font-size:1.2rem;font-weight:600;margin-bottom:0.4rem;">Keterbukaan &amp; Anonimisasi</div>
              <ul style="margin:0;padding-left:1.2rem;font-size:0.9rem;line-height:1.65;color:#1E201B;">
                <li><strong>Konteks Akademik:</strong> Artefak tugas mata kuliah Kecerdasan Komputasi (sistem pendukung keputusan berbasis logika fuzzy Takagi-Sugeno orde-0).</li>
                <li><strong>Non-Finansial:</strong> Tidak memuat perhitungan modal, harga beli, margin, atau rekomendasi anggaran belanja.</li>
                <li><strong>Cakupan Produk:</strong> Hanya untuk pakaian / thrift.</li>
                <li><strong>Anonimisasi:</strong> Identitas toko, lokasi, pemasok, dan kategori sensitif dianonimkan menjadi kode <code>CAT_01</code>–<code>CAT_08</code> (kategori bervolume tinggi diidentifikasi sebagai <code>CAT_05</code>).</li>
              </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    main()

"""
MA301 CCP — Atelier-Ruo-Themed Single-Panel Slide Charts (300 DPI)
Renders 10 airy, minimalist, single-panel figures matched exactly to either:
  - LIGHT SAND card surface (#E9DFD4) on #CEBCA9 slides
  - DARK ESPRESSO card surface (#2E1208) on #3B180B slides

Palette (derived directly from Atelier Ruo reference screenshots):
  Espresso Dark : #3B180B / #2E1208
  Sand Light    : #CEBCA9 / #E9DFD4
  Teal Glaze    : #289695 / #35B0AC
  Terracotta    : #B85A3A / #D97757
  Umber Text    : #3B1D0E / #6B4F3E
  Cream Text    : #F2E7DB / #CBB8A6

Usage:
    python src/render_atelier_charts.py
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_CSV = PROJECT_ROOT / "data" / "wikipedia_vital100_raw.csv"
OUT_JSON = PROJECT_ROOT / "outputs" / "analysis_results.json"
CHART_DIR = PROJECT_ROOT / "presentation" / "charts"

# Atelier Ruo Palette
BG_LIGHT_CARD = "#E9DFD4"
BG_DARK_CARD = "#2E1208"
ESPRESSO = "#3B1D0E"
UMBER_MUTED = "#6E5241"
CREAM = "#F2E7DB"
SAND_MUTED = "#CBB8A6"
TEAL_LIGHT = "#248784"
TEAL_DARK = "#36B5B0"
TERRA_LIGHT = "#B85032"
TERRA_DARK = "#E07A5F"
AMBER_DARK = "#E8A855"
GRID_LIGHT = "#D2C3B3"
GRID_DARK = "#4E291A"


def style_axes(ax, dark: bool) -> None:
    bg = BG_DARK_CARD if dark else BG_LIGHT_CARD
    fg = CREAM if dark else ESPRESSO
    muted = SAND_MUTED if dark else UMBER_MUTED
    grid = GRID_DARK if dark else GRID_LIGHT

    ax.set_facecolor(bg)
    ax.figure.set_facecolor(bg)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(grid)
    ax.spines["bottom"].set_color(grid)
    ax.tick_params(colors=muted, labelsize=10)
    ax.xaxis.label.set_color(fg)
    ax.yaxis.label.set_color(fg)
    ax.xaxis.label.set_fontsize(11)
    ax.yaxis.label.set_fontsize(11)
    ax.grid(axis="y", color=grid, linestyle=":", linewidth=0.9, alpha=0.85)


def load_all():
    with DATA_CSV.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["article_size_kb"] = float(r["article_size_kb"])
        r["edits_30d"] = int(r["edits_30d"])
        r["unique_editors_30d"] = int(r["unique_editors_30d"])
        r["anon_temp_edits_30d"] = int(r["anon_temp_edits_30d"])
        r["reverted_edits_30d"] = int(r["reverted_edits_30d"])
        r["is_protected"] = int(r["is_protected"])
    res = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    return rows, res


def main() -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    rows, res = load_all()

    size = np.array([r["article_size_kb"] for r in rows])
    edits = np.array([r["edits_30d"] for r in rows])
    rev = np.array([r["reverted_edits_30d"] for r in rows])
    anon = np.array([r["anon_temp_edits_30d"] for r in rows])
    prot = np.array([r["is_protected"] for r in rows])

    ds = res["descriptive"]["article_size_kb"]
    de = res["descriptive"]["edits_30d"]
    fs = res["frequency_tables"]["article_size_kb"]
    fe = res["frequency_tables"]["edits_30d"]
    ct_ls = res["conditional_probability"]["size_vs_storm"]
    pm = res["poisson_model"]
    sc = res["sampling_and_ci"]
    ht = res["hypothesis_test_9step"]
    cr = res["correlation_and_regression"]["primary_size_vs_edits"]
    pol = res["policy_evaluation"]

    plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 300, "savefig.bbox": "tight"})

    # ------------------------------------------------------------------
    # 1. Slide 5 (LIGHT): Histogram of Article Size (Sturges k=8)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    style_axes(ax, dark=False)
    edges = fs["edges"]
    freqs = [c["frequency_f"] for c in fs["classes"]]
    h = fs["class_width_h"]
    ax.bar(edges[:-1], freqs, width=h * 0.92, align="edge", color=ESPRESSO, alpha=0.88, edgecolor=BG_LIGHT_CARD, lw=1.2)
    ax.axvline(ds["mean_AM"], color=TERRA_LIGHT, ls="--", lw=2.2, label=f"Mean = {ds['mean_AM']:.1f} KB")
    ax.axvline(ds["median"], color=TEAL_LIGHT, ls="-.", lw=2.2, label=f"Median = {ds['median']:.1f} KB")
    for x0, f0 in zip(edges[:-1], freqs):
        if f0 > 0:
            ax.text(x0 + h * 0.46, f0 + 0.7, str(f0), ha="center", va="bottom", fontsize=10, fontweight="bold", color=ESPRESSO)
    ax.set_xlabel("Article Size in KB (8 groups of 45 KB)")
    ax.set_ylabel("Articles (n = 100)")
    ax.set_ylim(0, 36)
    ax.legend(frameon=True, facecolor=BG_LIGHT_CARD, edgecolor=GRID_LIGHT, fontsize=10, labelcolor=ESPRESSO)
    fig.savefig(CHART_DIR / "c01_size_hist_light.png", facecolor=BG_LIGHT_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 2. Slide 6 (DARK): Histogram of 30-Day Edits
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    style_axes(ax, dark=True)
    edges_e = fe["edges"]
    freqs_e = [c["frequency_f"] for c in fe["classes"]]
    he = fe["class_width_h"]
    ax.bar(edges_e[:-1], freqs_e, width=he * 0.90, align="edge", color=TEAL_DARK, alpha=0.90, edgecolor=BG_DARK_CARD, lw=1.2)
    ax.axvline(de["mean_AM"], color=TERRA_DARK, ls="--", lw=2.2, label=f"Mean = {de['mean_AM']:.2f} edits")
    ax.axvline(de["median"], color=AMBER_DARK, ls="-.", lw=2.2, label=f"Median = {de['median']:.1f} edits")
    for x0, f0 in zip(edges_e[:-1], freqs_e):
        if f0 > 0:
            ax.text(x0 + he * 0.45, f0 + 1.8, str(f0), ha="center", va="bottom", fontsize=10, fontweight="bold", color=CREAM)
    ax.annotate("Ali (85 edits)", xy=(82, 2.5), xytext=(60, 26),
                arrowprops=dict(arrowstyle="->", color=TERRA_DARK, lw=1.6),
                fontsize=10, fontweight="bold", color=TERRA_DARK)
    ax.set_xlabel("Edits in 30 Days (8 groups)")
    ax.set_ylabel("Articles (n = 100)")
    ax.set_ylim(0, 96)
    ax.legend(frameon=True, facecolor=BG_DARK_CARD, edgecolor=GRID_DARK, fontsize=10, labelcolor=CREAM)
    fig.savefig(CHART_DIR / "c02_edits_hist_dark.png", facecolor=BG_DARK_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 3. Slide 7 (LIGHT): Ogives for 30-Day Edits (Q1, Q2, Q3)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    style_axes(ax, dark=False)
    less_e = [0] + [c["cum_freq_less_than"] for c in fe["classes"]]
    more_e = [c["cum_freq_more_than"] for c in fe["classes"]] + [0]
    ax.plot(edges_e, less_e, marker="o", lw=2.6, ms=6.5, color=TEAL_LIGHT, label="Less-Than Ogive")
    ax.plot(edges_e, more_e, marker="s", lw=2.4, ms=6.0, ls="--", color=TERRA_LIGHT, label="More-Than Ogive")
    ax.axhline(75, color=ESPRESSO, ls=":", lw=1.2, alpha=0.6)
    ax.axhline(50, color=ESPRESSO, ls=":", lw=1.0, alpha=0.5)
    ax.annotate("Q3 = 9 edits\n(75% stay quiet)", xy=(9, 75), xytext=(24, 62),
                arrowprops=dict(arrowstyle="->", color=ESPRESSO, lw=1.5),
                fontsize=10, fontweight="bold", color=ESPRESSO,
                bbox=dict(boxstyle="round,pad=0.35", fc="#F5EEE6", ec=GRID_LIGHT))
    ax.set_xlabel("Class Boundary (30-Day Edits)")
    ax.set_ylabel("Cumulative Articles (%)")
    ax.set_ylim(-3, 106)
    ax.legend(loc="center right", frameon=True, facecolor=BG_LIGHT_CARD, edgecolor=GRID_LIGHT, fontsize=10, labelcolor=ESPRESSO)
    fig.savefig(CHART_DIR / "c03_edits_ogive_light.png", facecolor=BG_LIGHT_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 4. Slide 8 (DARK): Conditional Probability P(Storm | Size)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(6.8, 4.5))
    style_axes(ax, dark=True)
    cats = ["Large Articles\n(≥ 99.3 KB, n=50)", "Short Articles\n(< 99.3 KB, n=50)"]
    vals = [ct_ls["P_B_given_A"] * 100, ct_ls["P_B_given_notA"] * 100]
    bars = ax.bar(cats, vals, width=0.48, color=[TERRA_DARK, TEAL_DARK], alpha=0.92)
    ax.axhline(24.0, color=AMBER_DARK, ls="--", lw=2.0, label="Overall Storm Rate = 24.0% (If Independent)")
    for b, v, cnt in zip(bars, vals, [17, 7]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}%\n({cnt}/50)",
                ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=CREAM)
    ax.annotate("2.43× higher risk", xy=(0, 34), xytext=(0.48, 37.5),
                arrowprops=dict(arrowstyle="->", color=TERRA_DARK, lw=1.6),
                fontsize=10.5, fontweight="bold", color=TERRA_DARK,
                bbox=dict(boxstyle="round,pad=0.3", fc="#3B180B", ec=TERRA_DARK))
    ax.set_ylabel("P(Edit Storm ≥ 10 edits | Size) (%)")
    ax.set_ylim(0, 45)
    ax.legend(loc="upper right", frameon=True, facecolor=BG_DARK_CARD, edgecolor=GRID_DARK, fontsize=9.8, labelcolor=CREAM)
    fig.savefig(CHART_DIR / "c04_cond_storm_dark.png", facecolor=BG_DARK_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 5. Slide 9 (LIGHT): Open vs Protected Revert & Anon Rates
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.0, 4.5))
    style_axes(ax, dark=False)
    is_open = prot == 0
    x = np.arange(2)
    w = 0.34
    open_r = [float(np.mean((rev >= 1)[is_open]) * 100), float(np.mean((anon >= 1)[is_open]) * 100)]
    prot_r = [float(np.mean((rev >= 1)[~is_open]) * 100), float(np.mean((anon >= 1)[~is_open]) * 100)]
    b1 = ax.bar(x - w / 2, open_r, width=w, color=TERRA_LIGHT, alpha=0.92, label="Open / Unprotected (n=47)")
    b2 = ax.bar(x + w / 2, prot_r, width=w, color=TEAL_LIGHT, alpha=0.92, label="Protected (n=53)")
    for grp in (b1, b2):
        for b in grp:
            h_v = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h_v + 1.4, f"{h_v:.1f}%",
                    ha="center", va="bottom", fontsize=11, fontweight="bold", color=ESPRESSO)
    ax.set_xticks(x)
    ax.set_xticklabels(["Articles With ≥1\nReverted Edit", "Articles With ≥1\nAnonymous Edit"], fontsize=10.5)
    ax.set_ylabel("Share of Articles (%)")
    ax.set_ylim(0, 62)
    ax.legend(loc="upper right", frameon=True, facecolor=BG_LIGHT_CARD, edgecolor=GRID_LIGHT, fontsize=10, labelcolor=ESPRESSO)
    fig.savefig(CHART_DIR / "c05_prot_impact_light.png", facecolor=BG_LIGHT_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 6. Slide 10 (DARK): Observed vs Poisson(lambda=7.53)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    style_axes(ax, dark=True)
    b_lbl = [b["bucket"] for b in pm["buckets"]]
    obs_v = [b["observed_count"] for b in pm["buckets"]]
    exp_v = [b["expected_count"] for b in pm["buckets"]]
    x = np.arange(len(b_lbl))
    w = 0.37
    bo = ax.bar(x - w / 2, obs_v, width=w, color=TEAL_DARK, alpha=0.92, label="Observed Wikipedia (n=100)")
    be = ax.bar(x + w / 2, exp_v, width=w, color=TERRA_DARK, alpha=0.90, label="Poisson(λ = 7.53) Expected")
    for b, v in zip(bo, obs_v):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.9, str(v), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=TEAL_DARK)
    for b, v in zip(be, exp_v):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.9, f"{v:.1f}", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=TERRA_DARK)
    ax.set_xticks(x)
    ax.set_xticklabels(b_lbl, fontsize=9.8)
    ax.set_xlabel("30-Day Edit Count Bucket")
    ax.set_ylabel("Number of Articles")
    ax.set_ylim(0, 48)
    ax.legend(loc="upper right", frameon=True, facecolor=BG_DARK_CARD, edgecolor=GRID_DARK, fontsize=9.8, labelcolor=CREAM)
    fig.savefig(CHART_DIR / "c06_poisson_dark.png", facecolor=BG_DARK_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 7. Slide 12 (DARK): CLT Sampling Dist & 95% Z-CI
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.0, 4.5))
    style_axes(ax, dark=True)
    xbar = sc["edits_xbar"]
    se = sc["edits_SE_standard"]
    se_fpc = sc["edits_SE_fpc"]
    xs = np.linspace(xbar - 4.0 * se, xbar + 4.0 * se, 400)
    ys = stats.norm.pdf(xs, xbar, se)
    ys_f = stats.norm.pdf(xs, xbar, se_fpc)
    ax.plot(xs, ys, color=CREAM, lw=2.4, label=f"CLT Dist: SE = {se:.2f}")
    ax.plot(xs, ys_f, color=TEAL_DARK, lw=1.8, ls="--", label=f"With FPC: SE = {se_fpc:.2f}")
    lo95, hi95 = sc["ci_edits_standard"]["95%"]["lower"], sc["ci_edits_standard"]["95%"]["upper"]
    m = (xs >= lo95) & (xs <= hi95)
    ax.fill_between(xs[m], ys[m], color=TEAL_DARK, alpha=0.30, label=f"95% Z-CI: [{lo95:.2f}, {hi95:.2f}]")
    ax.axvline(xbar, color=CREAM, lw=1.6)
    ax.axvline(5.0, color=TERRA_DARK, ls=":", lw=2.4, label="Safe Limit μ₀ = 5.0 (Outside!)")
    ax.set_xlabel("Sample Mean Monthly Edits (x̄)")
    ax.set_ylabel("Density")
    ax.set_ylim(0, 0.52)
    ax.legend(loc="upper right", frameon=True, facecolor=BG_DARK_CARD, edgecolor=GRID_DARK, fontsize=9.5, labelcolor=CREAM)
    fig.savefig(CHART_DIR / "c07_clt_ci_dark.png", facecolor=BG_DARK_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 8. Slide 13 (LIGHT): Step-6 Critical-Region Curve (Lecture 14)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    style_axes(ax, dark=False)
    zs = np.linspace(-3.5, 4.0, 500)
    zpdf = stats.norm.pdf(zs)
    zc = ht["step5_z_crit_05"]
    zcalc = ht["step4_z_calc_standard"]
    ax.plot(zs, zpdf, color=ESPRESSO, lw=2.4, label="Standard Normal Z ~ N(0, 1)")
    ax.fill_between(zs[zs >= zc], zpdf[zs >= zc], color=TERRA_LIGHT, alpha=0.40, label=f"Rejection Region (α=0.05, Z > +{zc})")
    ax.fill_between(zs[zs < zc], zpdf[zs < zc], color=TEAL_LIGHT, alpha=0.14, label="Accept / Do Not Reject H₀ (95%)")
    ax.axvline(zc, color=TERRA_LIGHT, ls="--", lw=1.8)
    ax.axvline(zcalc, color=ESPRESSO, lw=2.2)
    ax.scatter([zcalc], [stats.norm.pdf(zcalc)], color=TERRA_LIGHT, s=90, zorder=5)
    ax.annotate(f"Z_calc = +{zcalc:.3f}\nREJECT H₀", xy=(zcalc, stats.norm.pdf(zcalc)), xytext=(2.55, 0.21),
                arrowprops=dict(arrowstyle="->", color=TERRA_LIGHT, lw=1.8),
                fontsize=10.5, fontweight="bold", color=TERRA_LIGHT,
                bbox=dict(boxstyle="round,pad=0.35", fc="#F5EEE6", ec=TERRA_LIGHT))
    ax.text(zc - 0.10, 0.30, f"z_crit\n+{zc}", ha="right", va="center", fontsize=9.8, fontweight="bold", color=TERRA_LIGHT, linespacing=1.15)
    ax.set_xlabel("Standard Normal Test Statistic (Z)")
    ax.set_ylabel("Density φ(z)")
    ax.set_xlim(-3.5, 4.0)
    ax.set_ylim(0, 0.48)
    ax.legend(loc="upper left", frameon=True, facecolor=BG_LIGHT_CARD, edgecolor=GRID_LIGHT, fontsize=9.5, labelcolor=ESPRESSO)
    fig.savefig(CHART_DIR / "c08_ztest_light.png", facecolor=BG_LIGHT_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 9. Slide 14 (DARK): Scatter + OLS Line (Article Size vs Edits)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    style_axes(ax, dark=True)
    open_m = prot == 0
    prot_m = prot == 1
    ax.scatter(size[open_m], edits[open_m], c=AMBER_DARK, s=55, alpha=0.90, edgecolors=BG_DARK_CARD, lw=0.7, label="Open (n=47)")
    ax.scatter(size[prot_m], edits[prot_m], c=TEAL_DARK, marker="^", s=60, alpha=0.88, edgecolors=BG_DARK_CARD, lw=0.5, label="Protected (n=53)")
    xl = np.linspace(np.min(size), np.max(size), 200)
    yl = cr["ols_intercept_a"] + cr["ols_slope_b"] * xl
    ax.plot(xl, yl, color=TERRA_DARK, lw=2.6, label=f"OLS: ŷ = {cr['ols_intercept_a']:.2f} + {cr['ols_slope_b']:.4f}x")
    ax.axhline(10, color=CREAM, ls="--", lw=1.3, alpha=0.65, label="Storm Line (10 edits)")
    ax.axvline(cr["size_kb_crossing_10_edits"], color=CREAM, ls=":", lw=1.2, alpha=0.55)
    ax.text(cr["size_kb_crossing_10_edits"] + 6, 56, f"ŷ = 10 at\n~{cr['size_kb_crossing_10_edits']:.0f} KB",
            fontsize=9.5, fontweight="bold", color=AMBER_DARK)
    for title, (dx, dy) in [("Ali", (8, -4)), ("Pakistan", (-65, 8)), ("Mathematical proof", (8, 4)), ("Rock music", (8, 4))]:
        r0 = next(x for x in rows if x["title"] == title)
        ax.annotate(title, xy=(r0["article_size_kb"], r0["edits_30d"]), xytext=(dx, dy),
                    textcoords="offset points", fontsize=9, fontweight="bold", color=CREAM,
                    arrowprops=dict(arrowstyle="-", color=SAND_MUTED, lw=0.7))
    ax.set_xlabel("Article Size in KB (17 to 362 KB)")
    ax.set_ylabel("30-Day Edits (Y)")
    ax.set_xlim(0, 385)
    ax.set_ylim(-3, 95)
    ax.legend(loc="upper right", frameon=True, facecolor=BG_DARK_CARD, edgecolor=GRID_DARK, fontsize=9.2, labelcolor=CREAM)
    fig.savefig(CHART_DIR / "c09_scatter_ols_dark.png", facecolor=BG_DARK_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 10. Slide 15 (LIGHT): Residual Plot
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    style_axes(ax, dark=False)
    yhat = cr["ols_intercept_a"] + cr["ols_slope_b"] * size
    resid = edits - yhat
    ax.axhline(0, color=TERRA_LIGHT, ls="--", lw=2.0)
    ax.scatter(size[open_m], resid[open_m], c=TERRA_LIGHT, s=52, alpha=0.88, edgecolors=BG_LIGHT_CARD, lw=0.7, label="Open Articles")
    ax.scatter(size[prot_m], resid[prot_m], c=ESPRESSO, marker="^", s=55, alpha=0.85, edgecolors=BG_LIGHT_CARD, lw=0.5, label="Protected Articles")
    for title, (dx, dy) in [("Ali", (8, -3)), ("Mathematical proof", (8, -2)), ("Pakistan", (-102, 8))]:
        idx = next(i for i, x in enumerate(rows) if x["title"] == title)
        ax.annotate(f"{title} ({resid[idx]:+.1f})", xy=(size[idx], resid[idx]), xytext=(dx, dy),
                    textcoords="offset points", fontsize=9.2, fontweight="bold", color=ESPRESSO,
                    arrowprops=dict(arrowstyle="-", color=UMBER_MUTED, lw=0.7))
    ax.set_xlabel("Article Size (KB)")
    ax.set_ylabel("Residual (Observed − Predicted Edits)")
    ax.set_xlim(0, 385)
    ax.legend(loc="upper right", frameon=True, facecolor=BG_LIGHT_CARD, edgecolor=GRID_LIGHT, fontsize=9.5, labelcolor=ESPRESSO)
    fig.savefig(CHART_DIR / "c10_residuals_light.png", facecolor=BG_LIGHT_CARD)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 11. Slide 16 (DARK): Operational Triage Map (47 Open Articles)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    style_axes(ax, dark=True)
    open_rows = [r for r in rows if r["is_protected"] == 0]
    t1_set = {a["title"] for a in pol["tier1_articles"]}
    t2_set = {a["title"] for a in pol["tier2_articles"]}

    ax.axvline(100, color=AMBER_DARK, ls="--", lw=1.4, alpha=0.8, label="100 KB Watch Line")
    ax.axvline(170, color=TERRA_DARK, ls=":", lw=1.6, alpha=0.85, label="170 KB Regression Line")
    ax.axhline(10, color=CREAM, ls="--", lw=1.3, alpha=0.65, label="10-Edit Storm Line")

    for r in open_rows:
        sz, ed, rv = r["article_size_kb"], r["edits_30d"], r["reverted_edits_30d"]
        ms = 65 + 50 * rv
        if r["title"] in t1_set:
            c, ec, z = TERRA_DARK, CREAM, 5
        elif r["title"] in t2_set:
            c, ec, z = AMBER_DARK, BG_DARK_CARD, 4
        else:
            c, ec, z = TEAL_DARK, BG_DARK_CARD, 3
        ax.scatter(sz, ed, s=ms, c=c, alpha=0.90, edgecolors=ec, lw=1.0, zorder=z)

    ann = {
        "Rock music": (-78, 16),
        "Knife": (-44, 20),
        "Pop music": (16, -20),
        "Imperialism": (-78, 22),
        "Arthropod": (16, -20),
        "Abiogenesis": (-28, 22),
        "Mathematical proof": (10, -3),
    }
    for r in open_rows:
        if r["title"] in ann:
            dx, dy = ann[r["title"]]
            tag = f"{r['title']} ({r['reverted_edits_30d']} rev)" if r["reverted_edits_30d"] > 0 else f"{r['title']} (0 rev)"
            ax.annotate(tag, xy=(r["article_size_kb"], r["edits_30d"]), xytext=(dx, dy),
                        textcoords="offset points", fontsize=8.8, fontweight="bold", color=CREAM,
                        arrowprops=dict(arrowstyle="->", color=SAND_MUTED, lw=0.8))

    ax.set_xlabel("Article Size in KB (47 Open Pages, bigger circle = more undos)")
    ax.set_ylabel("30-Day Edits")
    ax.set_xlim(10, 225)
    ax.set_ylim(-1.5, 36)
    ax.legend(loc="upper right", frameon=True, facecolor=BG_DARK_CARD, edgecolor=GRID_DARK, fontsize=8.8, labelcolor=CREAM)
    fig.savefig(CHART_DIR / "c11_triage_dark.png", facecolor=BG_DARK_CARD)
    plt.close(fig)

    print(f"Rendered 11 Atelier-themed single-panel charts to {CHART_DIR}")


if __name__ == "__main__":
    main()

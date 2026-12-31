"""
Renders ALL bespoke artwork, editorial case-study cards, live-app mockups, and
MA301 statistical charts in the EXACT Xotoe-Inspired Neo-Brutalist theme of the
deployed WikiGuard website (https://wikiguard-ma301.vercel.app):

  Hero Orange : #FF6B2B
  Camel Sand  : #F7E9D7
  Pure White  : #FFFFFF
  Ink Black   : #111111
  Accent Gold : #FFD000
  Muted Ink   : #555555

Overwrites presentation assets in place to keep disk footprint minimal.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
import numpy as np
from PIL import Image, ImageDraw
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_CSV = PROJECT_ROOT / "data" / "wikipedia_vital100_raw.csv"
OUT_JSON = PROJECT_ROOT / "outputs" / "analysis_results.json"
CHART_DIR = PROJECT_ROOT / "presentation" / "charts"
ASSET_DIR = PROJECT_ROOT / "presentation" / "assets"

ORANGE = "#FF6B2B"
ORANGE_DARK = "#D94F14"
CAMEL = "#F7E9D7"
WHITE = "#FFFFFF"
INK = "#111111"
MUTED = "#555555"
YELLOW = "#FFD000"
GRID_LIGHT = "#DDD0BE"
GRID_WHITE = "#E5E5E5"


def style_neo_axes(ax, bg_color: str, grid_color: str) -> None:
    ax.set_facecolor(bg_color)
    ax.figure.patch.set_facecolor(bg_color)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK)
        ax.spines[s].set_linewidth(1.5)
    ax.tick_params(colors=INK, labelsize=10, width=1.2)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)
    ax.xaxis.label.set_fontsize(11)
    ax.yaxis.label.set_fontsize(11)
    ax.xaxis.label.set_fontweight("bold")
    ax.yaxis.label.set_fontweight("bold")
    ax.grid(axis="y", color=grid_color, linestyle="--", linewidth=0.9)


def render_hero_and_cloud() -> None:
    """Renders exact website hero globe badge (White circle + Ink globe + Orange lock + Yellow stamp),
    subtle 44px orange grid backdrop, and Neo-Brutalist outlined white bottom-left cloud."""

    # 1. Subtle 44px hairline grid on Xotoe Orange (#FF6B2B) for Slide 1 & Slide 17
    GW, GH = 1600, 900
    grid_img = Image.new("RGB", (GW, GH), (0xFF, 0x6B, 0x2B))
    gd = ImageDraw.Draw(grid_img, "RGBA")
    step = 48
    for x in range(0, GW, step):
        gd.line([(x, 0), (x, GH)], fill=(17, 17, 17, 18), width=1)
    for y in range(0, GH, step):
        gd.line([(0, y), (GW, y)], fill=(17, 17, 17, 18), width=1)
    grid_img.save(ASSET_DIR / "hero_orange_grid.png")

    # 2. Website-exact Hero Globe Badge (matches index.html lines 64-92)
    fig, ax = plt.subplots(figsize=(5.6, 5.6))
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")
    ax.set_xlim(-0.3, 10.6)
    ax.set_ylim(-0.4, 10.5)
    ax.set_aspect("equal")
    ax.axis("off")

    cx, cy, R = 4.85, 5.25, 4.35
    # Hard Neo-Brutalist black offset shadow behind the white circle
    ax.add_patch(Circle((cx + 0.28, cy - 0.28), R, fc=INK, ec="none", zorder=1))
    # Crisp White main circle with thick Ink Black border
    ax.add_patch(Circle((cx, cy), R, fc=WHITE, ec=INK, lw=4.5, zorder=2))

    # Subtle ground shadow inside circle
    ax.add_patch(Ellipse((cx + 0.08, cy - 2.95), 4.0, 0.55, fc=INK, alpha=0.14, zorder=3))

    # Inner Wikipedia Globe (White fill, bold Ink outline)
    gr = 2.65
    gcy = cy + 0.15
    ax.add_patch(Circle((cx, gcy), gr, fc=WHITE, ec=INK, lw=3.8, zorder=4))

    # Latitude curves
    t = np.linspace(-1.0, 1.0, 120)
    for y_off, bend in [(0.65, -0.45), (-0.75, -0.45)]:
        xr = np.sqrt(np.clip(gr**2 - (y_off) ** 2, 0, gr**2))
        xs = cx + t * xr * 0.96
        ys = gcy + y_off + bend * (1 - t**2)
        ax.plot(xs, ys, color=INK, lw=2.3, solid_capstyle="round", zorder=5)

    # Central meridian & side longitudes
    ax.plot([cx, cx], [gcy - gr, gcy + gr], color=INK, lw=2.3, zorder=5)
    ty = np.linspace(-0.92, 0.92, 120)
    for sign in (-1, 1):
        xs = cx + sign * (1.05 + 0.35 * (1 - ty**2))
        ys = gcy + ty * gr * 0.94
        ax.plot(xs, ys, color=INK, lw=2.3, zorder=5)

    # Ink-black dripping glaze crown across top of globe (exact match to SVG path in index.html)
    ang = np.linspace(np.deg2rad(22), np.deg2rad(158), 160)
    top_x = cx + gr * np.cos(ang)
    top_y = gcy + gr * np.sin(ang)
    bot_x = np.linspace(top_x[-1], top_x[0], 160)
    xn = (bot_x - cx) / gr
    bot_y = gcy + 1.05 + 0.32 * np.sin(xn * 9.5) - 0.18 * np.cos(xn * 5.0)
    poly_pts = np.vstack([np.column_stack([top_x, top_y]), np.column_stack([bot_x, bot_y])])
    ax.add_patch(Polygon(poly_pts, closed=True, fc=INK, ec=INK, lw=1.0, zorder=6))

    # Padlock medallion on lower face (Ink Black circle + White border + Orange lock body)
    lcy = gcy - 0.55
    ax.add_patch(Circle((cx, lcy), 1.06, fc=INK, ec=WHITE, lw=4.0, zorder=7))
    # Shackle arc
    sh_ang = np.linspace(0, np.pi, 80)
    ax.plot(cx + 0.36 * np.cos(sh_ang), lcy + 0.18 + 0.36 * np.sin(sh_ang), color=WHITE, lw=4.5, solid_capstyle="round", zorder=8)
    ax.plot([cx - 0.36, cx - 0.36], [lcy - 0.02, lcy + 0.18], color=WHITE, lw=4.5, zorder=8)
    ax.plot([cx + 0.36, cx + 0.36], [lcy - 0.02, lcy + 0.18], color=WHITE, lw=4.5, zorder=8)
    # Lock body in Xotoe Orange
    ax.add_patch(FancyBboxPatch((cx - 0.52, lcy - 0.62), 1.04, 0.72,
                                boxstyle="round,pad=0.04,rounding_size=0.14", fc=ORANGE, ec=INK, lw=1.4, zorder=9))
    ax.add_patch(Circle((cx, lcy - 0.18), 0.11, fc=INK, zorder=10))
    ax.add_patch(Polygon([[cx - 0.05, lcy - 0.22], [cx + 0.05, lcy - 0.22],
                          [cx + 0.09, lcy - 0.48], [cx - 0.09, lcy - 0.48]], fc=INK, zorder=10))

    # Signal dots curving toward the yellow stamp
    for i, (dx_d, dy_d, al) in enumerate([(7.75, 2.35, 0.95), (8.05, 2.02, 0.72), (8.32, 1.66, 0.50), (8.56, 1.28, 0.35)]):
        ax.add_patch(Circle((dx_d, dy_d), 0.10, fc=INK, alpha=al, zorder=6))

    # Accent Yellow LIVE WIKI API circular stamp (bottom right, hard black shadow)
    sx, sy, sr = 8.95, 1.35, 1.12
    ax.add_patch(Circle((sx + 0.14, sy - 0.14), sr, fc=INK, ec="none", zorder=11))
    ax.add_patch(Circle((sx, sy), sr, fc=YELLOW, ec=INK, lw=3.2, zorder=12))
    ax.text(sx, sy + 0.22, "LIVE", color=INK, fontsize=12, fontweight="bold", ha="center", va="center", rotation=6, zorder=13, fontfamily="DejaVu Sans Mono")
    ax.text(sx, sy - 0.22, "WIKI API", color=INK, fontsize=10.5, fontweight="bold", ha="center", va="center", rotation=6, zorder=13, fontfamily="DejaVu Sans Mono")

    plt.tight_layout(pad=0.05)
    fig.savefig(ASSET_DIR / "hero_wikipedia_stoneware.png", dpi=300, transparent=True)
    plt.close(fig)

    # 3. Seamless White Bottom-Left Cloud with Neo-Brutalist Ink Outline (for Slide 1 & 17)
    CW, CH = 1800, 720
    cloud = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cloud)
    puffs = [
        (-280, 130, 560, 960),
        (210, 85, 1080, 980),
        (760, 235, 1490, 960),
        (1240, 420, 1780, 960),
        (0, 420, 1740, 720),
    ]
    # Crisp Ink Black border silhouette slightly expanded behind white cloud puffs
    b = 11
    for x0, y0, x1, y1 in puffs:
        cd.ellipse((x0 - b, y0 - b, x1 + b, y1 + b), fill=(0x11, 0x11, 0x11, 255))
    # Pure white cloud interior (seamless union, zero internal seams)
    for box in puffs:
        cd.ellipse(box, fill=(0xFF, 0xFF, 0xFF, 255))
    cloud.save(ASSET_DIR / "bottom_left_cloud.png")


def render_charts(rows: list[dict], res: dict) -> None:
    """Renders all 5 statistical charts used in the 17-slide deck in exact Xotoe website colors."""
    size = np.array([r["article_size_kb"] for r in rows], dtype=float)
    edits = np.array([r["edits_30d"] for r in rows], dtype=float)
    prot = np.array([r["is_protected"] for r in rows], dtype=int)

    fe = res["frequency_tables"]["edits_30d"]
    de = res["descriptive"]["edits_30d"]
    ct_ls = res["conditional_probability"]["size_vs_storm"]
    pm = res["poisson_model"]
    ht = res["hypothesis_test_9step"]
    cr = res["correlation_and_regression"]["primary_size_vs_edits"]

    plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 300, "savefig.bbox": "tight"})

    # 1. Slide 5 (White slide -> Camel card): 30-day Edits Histogram
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    style_neo_axes(ax, CAMEL, GRID_LIGHT)
    edges = fe["edges"]
    freqs = [c["frequency_f"] for c in fe["classes"]]
    h = fe["class_width_h"]
    ax.bar(edges[:-1], freqs, width=h * 0.88, align="edge", color=INK, edgecolor=INK, lw=1.2)
    ax.axvline(de["mean_AM"], color=ORANGE, ls="--", lw=2.5, label=f"Mean = {de['mean_AM']:.2f} edits")
    ax.axvline(de["median"], color=MUTED, ls="-.", lw=2.2, label=f"Median = {de['median']:.1f} edits")
    for x0, f0 in zip(edges[:-1], freqs):
        if f0 > 0:
            ax.text(x0 + h * 0.44, f0 + 1.8, str(f0), ha="center", va="bottom", fontsize=10, fontweight="bold", color=INK)
    ax.annotate("Ali (85 edits)", xy=(82, 2.5), xytext=(56, 28),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=2.0),
                fontsize=10, fontweight="bold", color=INK,
                bbox=dict(boxstyle="round,pad=0.3", fc=YELLOW, ec=INK, lw=1.5))
    ax.set_xlabel("Edits in 30 Days (8 Sturges groups)")
    ax.set_ylabel("Articles (n = 100)")
    ax.set_ylim(0, 96)
    ax.legend(frameon=True, facecolor=WHITE, edgecolor=INK, fontsize=10, labelcolor=INK)
    fig.savefig(CHART_DIR / "c02_edits_hist_light.png", facecolor=CAMEL)
    plt.close(fig)

    # 2. Slide 6 (Camel slide -> White card): Conditional Storm Risk
    fig, ax = plt.subplots(figsize=(6.8, 4.5))
    style_neo_axes(ax, WHITE, GRID_WHITE)
    cats = ["Large Articles\n(≥ 99.3 KB, n=50)", "Short Articles\n(< 99.3 KB, n=50)"]
    vals = [ct_ls["P_B_given_A"] * 100, ct_ls["P_B_given_notA"] * 100]
    bars = ax.bar(cats, vals, width=0.46, color=[ORANGE, INK], edgecolor=INK, lw=1.8)
    ax.axhline(24.0, color=INK, ls="--", lw=2.0, label="Overall Storm Rate = 24.0% (If Independent)")
    for b, v, cnt in zip(bars, vals, [17, 7]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}%\n({cnt}/50)",
                ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=INK)
    ax.annotate("2.43× higher risk", xy=(0, 34), xytext=(0.48, 37.5),
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.8),
                fontsize=10.5, fontweight="bold", color=INK,
                bbox=dict(boxstyle="round,pad=0.32", fc=YELLOW, ec=INK, lw=1.6))
    ax.set_ylabel("P(Edit Storm ≥ 10 edits | Size) (%)")
    ax.set_ylim(0, 46)
    ax.legend(loc="upper right", frameon=True, facecolor=CAMEL, edgecolor=INK, fontsize=9.8, labelcolor=INK)
    fig.savefig(CHART_DIR / "c04_cond_storm_dark.png", facecolor=WHITE)
    plt.close(fig)

    # 3. Slide 7 (White slide -> Camel card): Poisson vs Observed
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    style_neo_axes(ax, CAMEL, GRID_LIGHT)
    b_lbl = [b["bucket"] for b in pm["buckets"]]
    obs_v = [b["observed_count"] for b in pm["buckets"]]
    exp_v = [b["expected_count"] for b in pm["buckets"]]
    x = np.arange(len(b_lbl))
    w = 0.37
    bo = ax.bar(x - w / 2, obs_v, width=w, color=INK, edgecolor=INK, lw=1.2, label="Observed Wikipedia (n=100)")
    be = ax.bar(x + w / 2, exp_v, width=w, color=ORANGE, edgecolor=INK, lw=1.2, label="Poisson(λ = 7.53) Expected")
    for b, v in zip(bo, obs_v):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.9, str(v), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=INK)
    for b, v in zip(be, exp_v):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.9, f"{v:.1f}", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=ORANGE_DARK)
    ax.set_xticks(x)
    ax.set_xticklabels(b_lbl, fontsize=9.8, fontweight="bold")
    ax.set_xlabel("30-Day Edit Count Bucket")
    ax.set_ylabel("Number of Articles")
    ax.set_ylim(0, 48)
    ax.legend(loc="upper right", frameon=True, facecolor=WHITE, edgecolor=INK, fontsize=9.8, labelcolor=INK)
    fig.savefig(CHART_DIR / "c06_poisson_light.png", facecolor=CAMEL)
    plt.close(fig)

    # 4. Slide 11 (White slide -> Camel card): 9-Step Z-Test Critical Region
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    style_neo_axes(ax, CAMEL, GRID_LIGHT)
    zs = np.linspace(-3.5, 4.0, 500)
    zpdf = stats.norm.pdf(zs)
    zc = ht["step5_z_crit_05"]
    zcalc = ht["step4_z_calc_standard"]
    ax.plot(zs, zpdf, color=INK, lw=2.5, label="Standard Normal Z ~ N(0, 1)")
    ax.fill_between(zs[zs >= zc], zpdf[zs >= zc], color=ORANGE, alpha=0.58, label=f"Rejection Region (α=0.05, Z > +{zc})")
    ax.fill_between(zs[zs < zc], zpdf[zs < zc], color=WHITE, alpha=0.72, label="Accept / Do Not Reject H₀ (95%)")
    ax.axvline(zc, color=ORANGE, ls="--", lw=2.0)
    ax.axvline(zcalc, color=INK, lw=2.4)
    ax.scatter([zcalc], [stats.norm.pdf(zcalc)], color=YELLOW, edgecolors=INK, linewidths=1.8, s=110, zorder=5)
    ax.annotate(f"Z_calc = +{zcalc:.3f}\nREJECT H₀", xy=(zcalc, stats.norm.pdf(zcalc)), xytext=(2.55, 0.21),
                arrowprops=dict(arrowstyle="->", color=INK, lw=2.0),
                fontsize=10.5, fontweight="bold", color=INK,
                bbox=dict(boxstyle="round,pad=0.35", fc=YELLOW, ec=INK, lw=1.6))
    ax.text(zc - 0.10, 0.30, f"z_crit\n+{zc}", ha="right", va="center", fontsize=9.8, fontweight="bold", color=ORANGE_DARK, linespacing=1.15)
    ax.set_xlabel("Standard Normal Test Statistic (Z)")
    ax.set_ylabel("Density φ(z)")
    ax.set_xlim(-3.5, 4.0)
    ax.set_ylim(0, 0.48)
    ax.legend(loc="upper left", frameon=True, facecolor=WHITE, edgecolor=INK, fontsize=9.5, labelcolor=INK)
    fig.savefig(CHART_DIR / "c08_ztest_light.png", facecolor=CAMEL)
    plt.close(fig)

    # 5. Slide 12 (Camel slide -> White card): Scatter + OLS Line
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    style_neo_axes(ax, WHITE, GRID_WHITE)
    open_m = prot == 0
    prot_m = prot == 1
    ax.scatter(size[open_m], edits[open_m], c=ORANGE, s=64, alpha=0.95, edgecolors=INK, lw=0.9, label="Open (n=47)")
    ax.scatter(size[prot_m], edits[prot_m], c=INK, marker="^", s=64, alpha=0.88, edgecolors=WHITE, lw=0.6, label="Protected (n=53)")
    xl = np.linspace(np.min(size), np.max(size), 200)
    yl = cr["ols_intercept_a"] + cr["ols_slope_b"] * xl
    ax.plot(xl, yl, color=ORANGE, lw=3.0, label=f"OLS: ŷ = {cr['ols_intercept_a']:.2f} + {cr['ols_slope_b']:.4f}x")
    ax.axhline(10, color=INK, ls="--", lw=1.5, alpha=0.75, label="Storm Line (10 edits)")
    ax.axvline(cr["size_kb_crossing_10_edits"], color=MUTED, ls=":", lw=1.4, alpha=0.75)
    ax.text(cr["size_kb_crossing_10_edits"] + 6, 56, f"ŷ = 10 at\n~{cr['size_kb_crossing_10_edits']:.0f} KB",
            fontsize=9.5, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.25", fc=YELLOW, ec=INK, lw=1.2))
    for title, (dx, dy) in [("Ali", (8, -4)), ("Pakistan", (-65, 8)), ("Mathematical proof", (8, 4)), ("Rock music", (8, 4))]:
        r0 = next(x for x in rows if x["title"] == title)
        ax.annotate(title, xy=(r0["article_size_kb"], r0["edits_30d"]), xytext=(dx, dy),
                    textcoords="offset points", fontsize=9.2, fontweight="bold", color=INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.9) if title == "Pakistan" else None)
    ax.set_xlabel("Article Size in KB (17 to 362 KB)")
    ax.set_ylabel("30-Day Edits (Y)")
    ax.set_xlim(0, 388)
    ax.set_ylim(-4, 96)
    ax.legend(loc="upper right", frameon=True, facecolor=CAMEL, edgecolor=INK, fontsize=9.4, labelcolor=INK)
    fig.savefig(CHART_DIR / "c09_scatter_ols_dark.png", facecolor=WHITE)
    plt.close(fig)


def draw_neo_box(ax, x, y, w, h, fc, ec=INK, lw=1.6, r=0.2, sh=0.10, z=2):
    ax.add_patch(FancyBboxPatch((x + sh, y - sh), w, h, boxstyle=f"round,pad=0.04,rounding_size={r}", fc=INK, ec="none", zorder=z))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.04,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z + 1))


def render_editorial_visuals() -> None:
    """Renders the 5 custom editorial cards & website previews in exact Xotoe Neo-Brutalist style."""

    # 1. Slide 4 (Camel slide): API 3-Step Pipeline
    fig, ax = plt.subplots(figsize=(11.6, 2.35))
    fig.patch.set_facecolor(CAMEL)
    ax.set_facecolor(CAMEL)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 2.5)
    ax.axis("off")

    steps = [
        (0.18, "STEP 01", "Wikipedia Public API", "Connected live to 999\nLevel-3 Vital Articles", ORANGE),
        (4.33, "STEP 02", "Fair Random Pick", "Picked 100 pages using\nfixed seed 42 (no bias)", YELLOW),
        (8.48, "STEP 03", "30-Day Edit History", "Counted size, edits, editors\nundone edits and lock status", INK),
    ]
    for x0, tag, title, desc, col in steps:
        draw_neo_box(ax, x0, 0.25, 3.30, 1.98, WHITE, INK, 1.8, 0.18, 0.08, z=2)
        badge_txt = WHITE if col == INK else INK
        ax.add_patch(FancyBboxPatch((x0 + 0.22, 1.76), 1.05, 0.32, boxstyle="round,pad=0.02,rounding_size=0.12", fc=col, ec=INK, lw=1.2, zorder=4))
        ax.text(x0 + 0.745, 1.92, tag, color=badge_txt, fontsize=8.5, fontweight="bold", ha="center", va="center", zorder=5, fontfamily="DejaVu Sans Mono")
        ax.text(x0 + 0.22, 1.34, title, color=INK, fontsize=12.5, fontweight="bold", zorder=5, fontfamily="DejaVu Serif", style="italic")
        ax.text(x0 + 0.22, 0.68, desc, color=MUTED, fontsize=9.4, zorder=5, linespacing=1.3)

    for x_arr in [3.62, 7.77]:
        ax.add_patch(FancyArrowPatch((x_arr, 1.24), (x_arr + 0.58, 1.24),
                                     arrowstyle="-|>,head_length=8,head_width=5", color=INK, lw=2.4, zorder=5))
    plt.tight_layout(pad=0.08)
    fig.savefig(ASSET_DIR / "visual_api_pipeline.png", dpi=300, facecolor=CAMEL)
    plt.close(fig)

    # 2. Slide 8 (Camel slide -> White card): Seigenthaler Hoax
    fig, ax = plt.subplots(figsize=(6.4, 4.7))
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    draw_neo_box(ax, 0.35, 0.45, 9.20, 6.70, CAMEL, INK, 2.0, 0.24, 0.14, z=1)
    ax.add_patch(FancyBboxPatch((0.35, 6.24), 9.20, 0.91, boxstyle="round,pad=0.04,rounding_size=0.24", fc=ORANGE, ec=INK, lw=2.0, zorder=3))
    ax.add_patch(Rectangle((0.31, 6.14), 9.28, 0.38, fc=ORANGE, ec="none", zorder=3))
    ax.plot([0.31, 9.59], [6.14, 6.14], color=INK, lw=2.0, zorder=4)
    ax.text(0.78, 6.66, "USA TODAY  |  NOV 29, 2005", color=INK, fontsize=9.8, fontweight="bold", va="center", zorder=5, fontfamily="DejaVu Sans Mono")
    ax.add_patch(FancyBboxPatch((7.38, 6.44), 1.85, 0.42, boxstyle="round,pad=0.02,rounding_size=0.18", fc=YELLOW, ec=INK, lw=1.3, zorder=5))
    ax.text(8.30, 6.65, "FAMOUS HOAX", color=INK, fontsize=7.6, fontweight="bold", ha="center", va="center", zorder=6)

    ax.text(0.78, 5.48, "The Seigenthaler Hoax", color=INK, fontsize=19, fontweight="bold", style="italic", fontfamily="DejaVu Serif", zorder=5)
    ax.text(0.78, 4.92, "Anonymous editor posted a fake bio linking a journalist to assassinations.", color=MUTED, fontsize=8.4, zorder=5)

    for x0, big, lbl, col in [
        (0.75, "132", "Days Live\nUntouched", ORANGE),
        (3.70, "1", "Anonymous\nPrank Editor", INK),
        (6.65, "2005", "Led to Wiki\nSemi-Lock", INK),
    ]:
        draw_neo_box(ax, x0, 2.55, 2.50, 1.92, WHITE, INK, 1.5, 0.16, 0.08, z=4)
        ax.text(x0 + 1.25, 3.85, big, color=col, fontsize=23, fontweight="bold", ha="center", va="center", zorder=6)
        ax.text(x0 + 1.25, 2.98, lbl, color=INK, fontsize=9.0, fontweight="bold", ha="center", va="center", linespacing=1.2, zorder=6)

    draw_neo_box(ax, 0.75, 0.80, 8.40, 1.34, YELLOW, INK, 1.6, 0.16, 0.08, z=4)
    ax.text(4.95, 1.64, '"Wikipedia is a flawed and irresponsible research tool."',
            color=INK, fontsize=9.5, fontweight="bold", style="italic", ha="center", va="center", fontfamily="DejaVu Serif", zorder=6)
    ax.text(4.95, 1.08, "John Seigenthaler Sr.  |  USA Today Op-Ed (2005)", color=INK, fontsize=8.8, ha="center", va="center", zorder=6)
    plt.tight_layout(pad=0.12)
    fig.savefig(ASSET_DIR / "case_seigenthaler.png", dpi=300, facecolor=WHITE)
    plt.close(fig)

    # 3. Slide 9 (White slide -> Camel card): Toaster Hoax
    fig, ax = plt.subplots(figsize=(6.4, 4.7))
    fig.patch.set_facecolor(CAMEL)
    ax.set_facecolor(CAMEL)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    draw_neo_box(ax, 0.35, 0.45, 9.20, 6.70, WHITE, INK, 2.0, 0.24, 0.14, z=1)
    ax.add_patch(FancyBboxPatch((0.35, 6.24), 9.20, 0.91, boxstyle="round,pad=0.04,rounding_size=0.24", fc=INK, ec=INK, lw=2.0, zorder=3))
    ax.add_patch(Rectangle((0.31, 6.14), 9.28, 0.38, fc=INK, ec="none", zorder=3))
    ax.text(0.78, 6.66, "BBC NEWS  |  NOV 2022", color=YELLOW, fontsize=9.8, fontweight="bold", va="center", zorder=5, fontfamily="DejaVu Sans Mono")
    ax.add_patch(FancyBboxPatch((7.38, 6.44), 1.85, 0.42, boxstyle="round,pad=0.02,rounding_size=0.18", fc=ORANGE, ec=WHITE, lw=1.2, zorder=5))
    ax.text(8.30, 6.65, "10-YEAR HOAX", color=INK, fontsize=7.6, fontweight="bold", ha="center", va="center", zorder=6)

    ax.text(0.78, 5.48, "The Fake Toaster Inventor", color=INK, fontsize=19, fontweight="bold", style="italic", fontfamily="DejaVu Serif", zorder=5)
    ax.text(0.78, 4.92, "A student prank invented 'Alan MacMasters' and fooled news for 10 years.", color=MUTED, fontsize=8.4, zorder=5)

    for x0, big, lbl, col in [
        (0.75, "10 YRS", "Live on Wiki\n(2012–2022)", ORANGE),
        (3.70, "£50", "Bank of England\nNominee List", INK),
        (6.65, "0", "Real Primary\nSources Used", INK),
    ]:
        draw_neo_box(ax, x0, 2.55, 2.50, 1.92, CAMEL, INK, 1.5, 0.16, 0.08, z=4)
        ax.text(x0 + 1.25, 3.85, big, color=col, fontsize=21, fontweight="bold", ha="center", va="center", zorder=6)
        ax.text(x0 + 1.25, 2.98, lbl, color=INK, fontsize=9.0, fontweight="bold", ha="center", va="center", linespacing=1.2, zorder=6)

    draw_neo_box(ax, 0.75, 0.80, 8.40, 1.34, YELLOW, INK, 1.6, 0.16, 0.08, z=4)
    ax.text(4.95, 1.64, '"People should not cite encyclopedias in the first place."',
            color=INK, fontsize=9.4, fontweight="bold", style="italic", ha="center", va="center", fontfamily="DejaVu Serif", zorder=6)
    ax.text(4.95, 1.08, "Jimmy Wales, Wikipedia Co-Founder  |  BusinessWeek (2005)", color=INK, fontsize=8.8, ha="center", va="center", zorder=6)
    plt.tight_layout(pad=0.12)
    fig.savefig(ASSET_DIR / "case_toaster_hoax.png", dpi=300, facecolor=CAMEL)
    plt.close(fig)

    # 4. Slide 10 (Camel slide -> White card): Pakistan Live Dataset Case
    fig, ax = plt.subplots(figsize=(6.2, 4.7))
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    draw_neo_box(ax, 0.35, 0.45, 9.20, 6.70, CAMEL, INK, 2.0, 0.24, 0.14, z=1)
    ax.add_patch(FancyBboxPatch((0.35, 6.24), 9.20, 0.91, boxstyle="round,pad=0.04,rounding_size=0.24", fc=INK, ec=INK, lw=2.0, zorder=3))
    ax.add_patch(Rectangle((0.31, 6.14), 9.28, 0.38, fc=INK, ec="none", zorder=3))
    for i, c in enumerate([ORANGE, YELLOW, WHITE]):
        ax.add_patch(Circle((0.82 + i * 0.35, 6.66), 0.10, fc=c, ec="none", zorder=5))
    ax.text(2.05, 6.65, "en.wikipedia.org/wiki/Pakistan", color=WHITE, fontsize=9.8, va="center", fontweight="bold", zorder=5)
    ax.add_patch(FancyBboxPatch((7.05, 6.42), 2.25, 0.46, boxstyle="round,pad=0.03,rounding_size=0.22", fc=YELLOW, ec=INK, lw=1.2, zorder=5))
    ax.text(8.18, 6.65, "LOCKED PAGE", color=INK, fontsize=8.4, fontweight="bold", ha="center", va="center", zorder=6)

    ax.text(0.80, 5.52, "Pakistan", color=INK, fontsize=22, fontweight="bold", style="italic", fontfamily="DejaVu Serif", zorder=5)
    ax.text(0.80, 4.98, "Real article from our 100-page dataset  |  362 KB (largest page)", color=MUTED, fontsize=9.5, zorder=5)
    for y_line, w_line in [(4.46, 7.8), (4.12, 7.2), (3.78, 5.6)]:
        ax.add_patch(FancyBboxPatch((0.80, y_line), w_line, 0.13, boxstyle="round,pad=0.01,rounding_size=0.05", fc="#DFD0BE", ec="none", zorder=4))

    for x0, big, lbl, col in [
        (0.80, "36", "Edits in\n30 Days", INK),
        (3.70, "16", "Edits Undone\n(44% Reverts)", ORANGE),
        (6.60, "0", "Anon Edits\nAfter Lock", INK),
    ]:
        draw_neo_box(ax, x0, 1.35, 2.52, 2.00, WHITE, INK, 1.5, 0.16, 0.08, z=4)
        ax.text(x0 + 1.26, 2.72, big, color=col, fontsize=25, fontweight="bold", ha="center", va="center", zorder=6)
        ax.text(x0 + 1.26, 1.84, lbl, color=INK, fontsize=9.2, fontweight="bold", ha="center", va="center", linespacing=1.2, zorder=6)

    ax.text(4.95, 0.82, "High traffic attracts arguments and bad edits so moderators locked it",
            color=INK, fontsize=9.2, ha="center", va="center", style="italic", zorder=6)
    plt.tight_layout(pad=0.14)
    fig.savefig(ASSET_DIR / "case_pakistan_edit_war.png", dpi=300, facecolor=WHITE)
    plt.close(fig)

    # 5. Slide 13 (White slide -> Camel card): Exact Xotoe Live Website Showcase
    fig, ax = plt.subplots(figsize=(7.3, 4.9))
    fig.patch.set_facecolor(CAMEL)
    ax.set_facecolor(CAMEL)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    draw_neo_box(ax, 0.25, 0.25, 9.40, 6.68, CAMEL, INK, 2.0, 0.22, 0.12, z=1)
    # Top Xotoe Orange Navbar strip
    ax.add_patch(FancyBboxPatch((0.25, 6.08), 9.40, 0.85, boxstyle="round,pad=0.04,rounding_size=0.22", fc=ORANGE, ec=INK, lw=2.0, zorder=3))
    ax.add_patch(Rectangle((0.21, 5.96), 9.48, 0.36, fc=ORANGE, ec="none", zorder=3))
    ax.plot([0.21, 9.69], [5.96, 5.96], color=INK, lw=2.0, zorder=4)
    ax.text(0.62, 6.46, "◆ WikiGuard", color=INK, fontsize=11.5, fontweight="bold", style="italic", fontfamily="DejaVu Serif", va="center", zorder=5)
    ax.add_patch(FancyBboxPatch((3.15, 6.23), 3.30, 0.44, boxstyle="round,pad=0.02,rounding_size=0.12", fc=YELLOW, ec=INK, lw=1.4, zorder=5))
    ax.text(4.80, 6.45, "wikiguard-ma301.vercel.app", color=INK, fontsize=8.0, fontweight="bold", ha="center", va="center", zorder=6)
    draw_neo_box(ax, 6.95, 6.21, 2.40, 0.46, WHITE, INK, 1.5, 0.14, 0.05, z=5)
    ax.text(7.16, 6.44, "Search article", color=MUTED, fontsize=8.0, va="center", zorder=7)
    ax.text(9.12, 6.44, "Q", color=INK, fontsize=8.5, fontweight="bold", ha="right", va="center", zorder=7)

    # Section title + 5 Live Wikipedia Feed Tabs
    ax.text(0.62, 5.50, "Live article check", color=INK, fontsize=16, fontweight="bold", style="italic", fontfamily="DejaVu Serif", zorder=5)
    ax.text(9.32, 5.52, "Synced live · Wikipedia API", color=ORANGE_DARK, fontsize=8.0, fontweight="bold", ha="right", zorder=5)

    tabs = [("Trending Now", True), ("Homepage Featured", False), ("In the News", False), ("Edited Right Now", False), ("Open Only", False)]
    tx = 0.62
    for lbl, active in tabs:
        tw = 0.095 * len(lbl) + 0.34
        fc = INK if active else WHITE
        tc = WHITE if active else INK
        draw_neo_box(ax, tx, 4.78, tw, 0.38, fc, INK, 1.3, 0.19, 0.04, z=4)
        ax.text(tx + tw / 2, 4.97, lbl, color=tc, fontsize=6.7, fontweight="bold", ha="center", va="center", zorder=6)
        tx += tw + 0.10

    # 4 White Neo-Brutalist Live Feed Cards
    cards = [
        ("King (2026 film)", "618K views", "55.9 KB", "Protected", False),
        ("Avengers: Doomsday", "433K views", "198.4 KB", "Protected", False),
        ("Saturday night special", "346K views", "18.4 KB", "Open Page", True),
        ("Cédric Doumbé", "308K views", "58.7 KB", "Open Page", True),
    ]
    cx = 0.62
    for title, views, sz, st, is_open in cards:
        draw_neo_box(ax, cx, 0.72, 2.02, 3.70, WHITE, INK, 1.6, 0.16, 0.08, z=4)
        art_bg = YELLOW if is_open else CAMEL
        ax.add_patch(FancyBboxPatch((cx + 0.12, 3.20), 1.78, 1.04, boxstyle="round,pad=0.02,rounding_size=0.10", fc=art_bg, ec=INK, lw=1.1, zorder=6))
        ax.add_patch(Circle((cx + 1.01, 3.72), 0.32, fc=ORANGE if is_open else INK, ec=INK, lw=1.4, zorder=7))
        ax.text(cx + 0.12, 2.84, "TRENDING LIVE", color=ORANGE_DARK if is_open else MUTED, fontsize=6.2, fontweight="bold", zorder=6)
        short_t = title if len(title) <= 17 else title[:16] + "…"
        ax.text(cx + 0.12, 2.44, short_t, color=INK, fontsize=7.9, fontweight="bold", zorder=6)
        ax.text(cx + 0.12, 1.94, views, color=MUTED, fontsize=7.3, zorder=6)
        ax.text(cx + 0.12, 1.60, sz, color=INK, fontsize=7.5, fontweight="bold", zorder=6)
        st_bg = ORANGE if is_open else INK
        st_tc = INK if is_open else WHITE
        ax.add_patch(FancyBboxPatch((cx + 0.12, 0.92), 1.25, 0.34, boxstyle="round,pad=0.02,rounding_size=0.14", fc=st_bg, ec=INK, lw=1.0, zorder=6))
        ax.text(cx + 0.745, 1.09, st, color=st_tc, fontsize=6.7, fontweight="bold", ha="center", va="center", zorder=7)
        cx += 2.22

    plt.tight_layout(pad=0.08)
    fig.savefig(ASSET_DIR / "wikiguard_live_app_showcase.png", dpi=300, facecolor=CAMEL)
    plt.close(fig)

    # 6. Slide 14 (Camel slide -> White card): Exact Xotoe Live Pop-Up Preview
    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    draw_neo_box(ax, 0.25, 0.25, 9.40, 6.68, WHITE, INK, 2.0, 0.22, 0.12, z=1)
    # Top Orange Modal Header Bar (exact match to .modal-top-bar)
    ax.add_patch(FancyBboxPatch((0.25, 6.12), 9.40, 0.81, boxstyle="round,pad=0.04,rounding_size=0.22", fc=ORANGE, ec=INK, lw=2.0, zorder=3))
    ax.add_patch(Rectangle((0.21, 6.02), 9.48, 0.36, fc=ORANGE, ec="none", zorder=3))
    ax.plot([0.21, 9.69], [6.02, 6.02], color=INK, lw=2.0, zorder=4)
    ax.text(0.60, 6.48, "LIVE STATUS: OPEN (EDITABLE BY ANYONE)", color=INK, fontsize=8.4, fontweight="bold", va="center", zorder=5, fontfamily="DejaVu Sans Mono")
    ax.add_patch(FancyBboxPatch((6.80, 6.26), 2.50, 0.42, boxstyle="round,pad=0.02,rounding_size=0.20", fc=YELLOW, ec=INK, lw=1.4, zorder=5))
    ax.text(8.05, 6.47, "TIER 1 · LOCK NOW", color=INK, fontsize=8.0, fontweight="bold", ha="center", va="center", zorder=6)

    ax.text(0.62, 5.56, "Rock music", color=INK, fontsize=18, fontweight="bold", style="italic", fontfamily="DejaVu Serif", zorder=5)
    draw_neo_box(ax, 0.62, 4.92, 2.40, 0.40, CAMEL, INK, 1.3, 0.18, 0.04, z=4)
    ax.text(1.82, 5.12, "Read on Wikipedia ↗", color=INK, fontsize=8.0, fontweight="bold", ha="center", va="center", zorder=6)
    draw_neo_box(ax, 3.22, 4.92, 2.40, 0.40, ORANGE, INK, 1.3, 0.18, 0.04, z=4)
    ax.text(4.42, 5.12, "Edit on Wikipedia ↗", color=INK, fontsize=8.0, fontweight="bold", ha="center", va="center", zorder=6)

    # Reader Trust Banner (Yellow highlight)
    draw_neo_box(ax, 0.62, 3.68, 8.68, 1.00, YELLOW, INK, 1.6, 0.16, 0.06, z=4)
    ax.add_patch(FancyBboxPatch((0.85, 4.28), 2.45, 0.28, boxstyle="round,pad=0.02,rounding_size=0.14", fc=ORANGE, ec=INK, lw=1.1, zorder=6))
    ax.text(2.075, 4.42, "MANIPULATION RISK", color=INK, fontsize=7.4, fontweight="bold", ha="center", va="center", zorder=7)
    ax.text(0.85, 3.92, "28 trusted sources, 1 caution link, 8 undone edits & 2 anon edits", color=INK, fontsize=8.2, fontweight="bold", zorder=6)
    ax.text(9.02, 4.38, "SOURCE TRUST", color=INK, fontsize=6.7, fontweight="bold", ha="right", zorder=6)
    ax.text(9.02, 3.92, "50%", color=INK, fontsize=17, fontweight="bold", ha="right", zorder=6)

    # Two side-by-side Camel panels: Who Just Edited & Reliable Sources
    draw_neo_box(ax, 0.62, 0.60, 4.18, 2.82, CAMEL, INK, 1.5, 0.16, 0.06, z=4)
    ax.text(0.85, 3.10, "WHO JUST EDITED (LIVE)", color=ORANGE_DARK, fontsize=8.0, fontweight="bold", zorder=6)
    y_e = 2.58
    for usr, tag, tm, col in [
        ("~2026-65676-68", "ANON · UNDONE", "5d ago", ORANGE_DARK),
        ("Cringechancellor", "REGISTERED", "6d ago", INK),
        ("Moneymonkey9", "REGISTERED · REVERT", "9d ago", ORANGE_DARK),
    ]:
        ax.text(0.85, y_e, usr, color=INK, fontsize=8.6, fontweight="bold", zorder=6)
        ax.text(4.56, y_e, tm, color=MUTED, fontsize=7.4, ha="right", zorder=6)
        ax.text(0.85, y_e - 0.28, tag, color=col, fontsize=7.3, fontweight="bold", zorder=6)
        y_e -= 0.76

    draw_neo_box(ax, 5.12, 0.60, 4.18, 2.82, CAMEL, INK, 1.5, 0.16, 0.06, z=4)
    ax.text(5.35, 3.10, "RELIABLE SOURCES (LIVE)", color=INK, fontsize=8.0, fontweight="bold", zorder=6)
    y_s = 2.58
    for badge, dom, col in [
        ("TRUSTED", "britannica.com", INK),
        ("TRUSTED", "theguardian.com", INK),
        ("TRUSTED", "lmc.gatech.edu", INK),
        ("CAUTION", "imdb.com", ORANGE_DARK),
    ]:
        ax.text(5.35, y_s, badge, color=col, fontsize=7.4, fontweight="bold", zorder=6)
        ax.text(6.46, y_s, dom, color=INK, fontsize=8.2, zorder=6)
        ax.text(9.08, y_s, "Verify ↗", color=ORANGE_DARK, fontsize=7.4, fontweight="bold", ha="right", zorder=6)
        y_s -= 0.55

    plt.tight_layout(pad=0.08)
    fig.savefig(ASSET_DIR / "wikiguard_popup_preview.png", dpi=300, facecolor=WHITE)
    plt.close(fig)


def main() -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    with DATA_CSV.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("article_size_kb",):
            r[k] = float(r[k])
        for k in ("edits_30d", "is_protected"):
            r[k] = int(r[k])
    res = json.loads(OUT_JSON.read_text(encoding="utf-8"))

    render_hero_and_cloud()
    render_charts(rows, res)
    render_editorial_visuals()
    print("Rendered ALL Xotoe Neo-Brutalist website-themed artwork, charts, and case visuals!")


if __name__ == "__main__":
    main()

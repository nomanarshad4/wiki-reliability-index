"""
Renders additional Atelier-themed editorial visuals & light-mode charts for our
synced 17-slide 5-member presentation:
  1. c02_edits_hist_light.png    — Light parchment histogram of 30-day edits (Slide 5)
  2. c06_poisson_light.png       — Light parchment Poisson(7.53) vs Observed chart (Slide 7)
  3. case_seigenthaler.png       — Editorial visual for Case Study: Seigenthaler 2005 (Slide 8)
  4. case_toaster_hoax.png       — Editorial visual for Case Study: Alan MacMasters 2012-2022 (Slide 9)
  5. wikiguard_popup_preview.png — Crisp editorial preview of WikiGuard's live Rock music pop-up
                                   showing Reader Trust, Who Just Edited, and Reliable Sources (Slide 14)
"""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = PROJECT_ROOT / "outputs" / "analysis_results.json"
CHART_DIR = PROJECT_ROOT / "presentation" / "charts"
ASSET_DIR = PROJECT_ROOT / "presentation" / "assets"

BG_LIGHT = "#E9DFD4"
BG_DARK = "#2E1208"
ESPRESSO = "#3B1D0E"
UMBER = "#6E5241"
CREAM = "#F2E7DB"
SAND = "#D2BFAD"
TEAL_L = "#248784"
TEAL_D = "#36B5B0"
TERRA_L = "#B85032"
TERRA_D = "#E07A5F"
GOLD = "#E8A855"
GRID_L = "#D2C3B3"
BORDER_D = "#5C3625"
FOREST = "#1D3024"
FOREST_CARD = "#263D2E"
FOREST_BDR = "#354C3D"
CORAL = "#FF7854"


def render_light_charts(res: dict) -> None:
    fe = res["frequency_tables"]["edits_30d"]
    de = res["descriptive"]["edits_30d"]
    pm = res["poisson_model"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 300, "savefig.bbox": "tight"})

    # 1. Light Histogram of 30-day edits (Slide 5)
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    ax.set_facecolor(BG_LIGHT)
    fig.patch.set_facecolor(BG_LIGHT)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(GRID_L)
    ax.tick_params(colors=UMBER, labelsize=10)
    ax.grid(axis="y", color=GRID_L, ls=":", lw=0.9)

    edges = fe["edges"]
    freqs = [c["frequency_f"] for c in fe["classes"]]
    h = fe["class_width_h"]
    ax.bar(edges[:-1], freqs, width=h * 0.90, align="edge", color=ESPRESSO, alpha=0.88, edgecolor=BG_LIGHT, lw=1.2)
    ax.axvline(de["mean_AM"], color=TERRA_L, ls="--", lw=2.2, label=f"Mean = {de['mean_AM']:.2f} edits")
    ax.axvline(de["median"], color=TEAL_L, ls="-.", lw=2.2, label=f"Median = {de['median']:.1f} edits")
    for x0, f0 in zip(edges[:-1], freqs):
        if f0 > 0:
            ax.text(x0 + h * 0.45, f0 + 1.8, str(f0), ha="center", va="bottom", fontsize=10, fontweight="bold", color=ESPRESSO)
    ax.annotate("Ali (85 edits)", xy=(82, 2.5), xytext=(58, 28),
                arrowprops=dict(arrowstyle="->", color=TERRA_L, lw=1.6),
                fontsize=10, fontweight="bold", color=TERRA_L)
    ax.set_xlabel("Edits in 30 Days (8 Sturges groups)", color=ESPRESSO, fontsize=11)
    ax.set_ylabel("Articles (n = 100)", color=ESPRESSO, fontsize=11)
    ax.set_ylim(0, 96)
    ax.legend(frameon=True, facecolor=BG_LIGHT, edgecolor=GRID_L, fontsize=10, labelcolor=ESPRESSO)
    fig.savefig(CHART_DIR / "c02_edits_hist_light.png", facecolor=BG_LIGHT)
    plt.close(fig)

    # 2. Light Poisson vs Observed (Slide 7)
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    ax.set_facecolor(BG_LIGHT)
    fig.patch.set_facecolor(BG_LIGHT)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(GRID_L)
    ax.tick_params(colors=UMBER, labelsize=10)
    ax.grid(axis="y", color=GRID_L, ls=":", lw=0.9)

    b_lbl = [b["bucket"] for b in pm["buckets"]]
    obs_v = [b["observed_count"] for b in pm["buckets"]]
    exp_v = [b["expected_count"] for b in pm["buckets"]]
    x = np.arange(len(b_lbl))
    w = 0.37
    bo = ax.bar(x - w / 2, obs_v, width=w, color=TEAL_L, alpha=0.92, label="Observed Wikipedia (n=100)")
    be = ax.bar(x + w / 2, exp_v, width=w, color=TERRA_L, alpha=0.88, label="Poisson(λ = 7.53) Expected")
    for b, v in zip(bo, obs_v):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.9, str(v), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=TEAL_L)
    for b, v in zip(be, exp_v):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.9, f"{v:.1f}", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=TERRA_L)
    ax.set_xticks(x)
    ax.set_xticklabels(b_lbl, fontsize=9.8)
    ax.set_xlabel("30-Day Edit Count Bucket", color=ESPRESSO, fontsize=11)
    ax.set_ylabel("Number of Articles", color=ESPRESSO, fontsize=11)
    ax.set_ylim(0, 48)
    ax.legend(loc="upper right", frameon=True, facecolor=BG_LIGHT, edgecolor=GRID_L, fontsize=9.8, labelcolor=ESPRESSO)
    fig.savefig(CHART_DIR / "c06_poisson_light.png", facecolor=BG_LIGHT)
    plt.close(fig)


def make_seigenthaler_visual() -> None:
    """Editorial timeline & newspaper clip card for the 2005 Seigenthaler controversy (Dark slide)."""
    fig, ax = plt.subplots(figsize=(6.4, 4.7))
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    card = FancyBboxPatch((0.35, 0.45), 9.3, 6.7, boxstyle="round,pad=0.12,rounding_size=0.3",
                          fc="#F5EEE6", ec=BORDER_D, lw=1.5)
    ax.add_patch(card)

    # Top masthead strip
    ax.add_patch(FancyBboxPatch((0.35, 6.25), 9.3, 0.90, boxstyle="round,pad=0.12,rounding_size=0.3", fc=ESPRESSO, ec="none"))
    ax.add_patch(Rectangle((0.23, 6.12), 9.54, 0.42, fc=ESPRESSO, ec="none"))
    ax.text(0.85, 6.66, "USA TODAY  |  NOV 29, 2005", color=GOLD, fontsize=10, fontweight="bold", va="center")
    ax.text(9.2, 6.66, "FAMOUS HOAX", color=TERRA_D, fontsize=9, fontweight="bold", va="center", ha="right")

    ax.text(0.85, 5.52, "The Seigenthaler Hoax", color=ESPRESSO, fontsize=19, fontweight="bold", fontfamily="DejaVu Serif")
    ax.text(0.85, 4.96, "Anonymous editor posted a fake bio linking a journalist to assassinations.",
            color=UMBER, fontsize=8.4)

    # 3 big visual milestone cards
    boxes = [
        (0.80, "132", "Days Live\nUntouched", TERRA_L),
        (3.75, "1", "Anonymous\nPrank Editor", ESPRESSO),
        (6.70, "2005", "Led to Wiki\nSemi-Lock", TEAL_L),
    ]
    for x0, big, lbl, col in boxes:
        ax.add_patch(FancyBboxPatch((x0, 2.55), 2.50, 1.95, boxstyle="round,pad=0.06,rounding_size=0.2",
                                    fc="#E9DFD4", ec="#C8B7A6", lw=1.1))
        ax.text(x0 + 1.25, 3.88, big, color=col, fontsize=24, fontweight="bold", ha="center", va="center")
        ax.text(x0 + 1.25, 3.00, lbl, color=ESPRESSO, fontsize=9.3, fontweight="bold", ha="center", va="center", linespacing=1.2)

    # Verified Quote strip
    ax.add_patch(FancyBboxPatch((0.80, 0.80), 8.40, 1.38, boxstyle="round,pad=0.08,rounding_size=0.18",
                                fc="#E9DFD4", ec=TERRA_L, lw=1.2))
    ax.text(5.0, 1.66, '"Wikipedia is a flawed and irresponsible research tool."',
            color=ESPRESSO, fontsize=9.6, fontweight="bold", style="italic", ha="center", va="center", fontfamily="DejaVu Serif")
    ax.text(5.0, 1.08, "John Seigenthaler Sr.  |  USA Today Op-Ed (2005)",
            color=UMBER, fontsize=9.0, ha="center", va="center")

    plt.tight_layout(pad=0.15)
    fig.savefig(ASSET_DIR / "case_seigenthaler.png", dpi=300, facecolor=BG_DARK)
    plt.close(fig)


def make_toaster_hoax_visual() -> None:
    """Editorial visual for the 2012-2022 Alan MacMasters Toaster Hoax (Light slide)."""
    fig, ax = plt.subplots(figsize=(6.4, 4.7))
    fig.patch.set_facecolor(BG_LIGHT)
    ax.set_facecolor(BG_LIGHT)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    card = FancyBboxPatch((0.35, 0.45), 9.3, 6.7, boxstyle="round,pad=0.12,rounding_size=0.3",
                          fc="#F5EEE6", ec="#C5B4A3", lw=1.5)
    ax.add_patch(card)

    ax.add_patch(FancyBboxPatch((0.35, 6.25), 9.3, 0.90, boxstyle="round,pad=0.12,rounding_size=0.3", fc=ESPRESSO, ec="none"))
    ax.add_patch(Rectangle((0.23, 6.12), 9.54, 0.42, fc=ESPRESSO, ec="none"))
    ax.text(0.85, 6.66, "BBC NEWS  |  NOV 2022", color=GOLD, fontsize=10, fontweight="bold", va="center")
    ax.text(9.2, 6.66, "10-YEAR HOAX", color=TERRA_D, fontsize=9, fontweight="bold", va="center", ha="right")

    ax.text(0.85, 5.52, "The Fake Toaster Inventor", color=ESPRESSO, fontsize=19, fontweight="bold", fontfamily="DejaVu Serif")
    ax.text(0.85, 4.96, "A student prank invented 'Alan MacMasters' and fooled news for 10 years.",
            color=UMBER, fontsize=8.4)

    boxes = [
        (0.80, "10 YRS", "Live on Wiki\n(2012–2022)", TERRA_L),
        (3.75, "£50", "Bank of England\nNominee List", ESPRESSO),
        (6.70, "0", "Real Primary\nSources Used", TEAL_L),
    ]
    for x0, big, lbl, col in boxes:
        ax.add_patch(FancyBboxPatch((x0, 2.55), 2.50, 1.95, boxstyle="round,pad=0.06,rounding_size=0.2",
                                    fc="#E9DFD4", ec="#C8B7A6", lw=1.1))
        ax.text(x0 + 1.25, 3.88, big, color=col, fontsize=22, fontweight="bold", ha="center", va="center")
        ax.text(x0 + 1.25, 3.00, lbl, color=ESPRESSO, fontsize=9.3, fontweight="bold", ha="center", va="center", linespacing=1.2)

    ax.add_patch(FancyBboxPatch((0.80, 0.80), 8.40, 1.38, boxstyle="round,pad=0.08,rounding_size=0.18",
                                fc="#E9DFD4", ec=TEAL_L, lw=1.2))
    ax.text(5.0, 1.66, '"People should not cite encyclopedias in the first place."',
            color=ESPRESSO, fontsize=9.5, fontweight="bold", style="italic", ha="center", va="center", fontfamily="DejaVu Serif")
    ax.text(5.0, 1.08, "Jimmy Wales, Wikipedia Co-Founder  |  BusinessWeek (2005)",
            color=UMBER, fontsize=9.0, ha="center", va="center")

    plt.tight_layout(pad=0.15)
    fig.savefig(ASSET_DIR / "case_toaster_hoax.png", dpi=300, facecolor=BG_LIGHT)
    plt.close(fig)


def make_popup_preview_visual() -> None:
    """Crisp visual preview of WikiGuard's live Rock music pop-up (Reader Trust + Editors + Sources)."""
    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    # Forest-green WikiGuard pop-up dialog
    ax.add_patch(FancyBboxPatch((0.25, 0.25), 9.5, 6.7, boxstyle="round,pad=0.10,rounding_size=0.28",
                                fc=FOREST_CARD, ec=FOREST_BDR, lw=1.8))
    # Header bar
    ax.text(0.65, 6.55, "LIVE STATUS: OPEN (EDITABLE BY ANYONE)", color=CORAL, fontsize=8.8, fontweight="bold")
    ax.add_patch(FancyBboxPatch((6.85, 6.32), 2.55, 0.44, boxstyle="round,pad=0.03,rounding_size=0.22", fc=CORAL, ec="none"))
    ax.text(8.12, 6.54, "TIER 1 · LOCK NOW", color=FOREST, fontsize=8.3, fontweight="bold", ha="center", va="center")

    ax.text(0.65, 5.82, "Rock music", color="#F4ECE2", fontsize=18, fontweight="bold")
    ax.add_patch(FancyBboxPatch((0.65, 5.15), 2.45, 0.42, boxstyle="round,pad=0.03,rounding_size=0.2", fc=FOREST, ec=FOREST_BDR, lw=1))
    ax.text(1.88, 5.36, "Read on Wikipedia ↗", color="#F4ECE2", fontsize=8.2, fontweight="bold", ha="center", va="center")
    ax.add_patch(FancyBboxPatch((3.28, 5.15), 2.45, 0.42, boxstyle="round,pad=0.03,rounding_size=0.2", fc=CORAL, ec="none"))
    ax.text(4.50, 5.36, "Edit on Wikipedia ↗", color=FOREST, fontsize=8.2, fontweight="bold", ha="center", va="center")

    # Reader Trust Banner
    ax.add_patch(FancyBboxPatch((0.65, 3.85), 8.70, 1.05, boxstyle="round,pad=0.06,rounding_size=0.18",
                                fc="#38251F", ec=CORAL, lw=1.2))
    ax.add_patch(FancyBboxPatch((0.88, 4.48), 2.45, 0.30, boxstyle="round,pad=0.02,rounding_size=0.15", fc=CORAL, ec="none"))
    ax.text(2.10, 4.63, "MANIPULATION RISK", color=FOREST, fontsize=7.6, fontweight="bold", ha="center", va="center")
    ax.text(0.88, 4.10, "28 trusted sources, 1 caution link, 8 undone edits & 2 anon edits",
            color="#F4ECE2", fontsize=8.4)
    ax.text(9.05, 4.58, "SOURCE TRUST", color="#A8B8AD", fontsize=6.8, ha="right")
    ax.text(9.05, 4.12, "50%", color="#F4ECE2", fontsize=17, fontweight="bold", ha="right")

    # Two side-by-side live tab previews: Who Just Edited & Reliable Sources
    # Left panel: Who Just Edited
    ax.add_patch(FancyBboxPatch((0.65, 0.65), 4.20, 2.90, boxstyle="round,pad=0.06,rounding_size=0.18",
                                fc=FOREST, ec=FOREST_BDR, lw=1.1))
    ax.text(0.88, 3.22, "WHO JUST EDITED (LIVE)", color=CORAL, fontsize=8.2, fontweight="bold")
    edits_demo = [
        ("~2026-65676-68", "ANON · UNDONE", "5d ago", CORAL),
        ("Cringechancellor", "REGISTERED", "6d ago", TEAL_D),
        ("Moneymonkey9", "REGISTERED · REVERT", "9d ago", GOLD),
    ]
    y_e = 2.68
    for usr, tag, tm, col in edits_demo:
        ax.text(0.88, y_e, usr, color="#F4ECE2", fontsize=8.8, fontweight="bold")
        ax.text(4.62, y_e, tm, color="#A8B8AD", fontsize=7.5, ha="right")
        ax.text(0.88, y_e - 0.30, tag, color=col, fontsize=7.5, fontweight="bold")
        y_e -= 0.78

    # Right panel: Reliable Sources
    ax.add_patch(FancyBboxPatch((5.15, 0.65), 4.20, 2.90, boxstyle="round,pad=0.06,rounding_size=0.18",
                                fc=FOREST, ec=FOREST_BDR, lw=1.1))
    ax.text(5.38, 3.22, "RELIABLE SOURCES (LIVE)", color=TEAL_D, fontsize=8.2, fontweight="bold")
    srcs_demo = [
        ("TRUSTED", "britannica.com", TEAL_D),
        ("TRUSTED", "theguardian.com", TEAL_D),
        ("TRUSTED", "lmc.gatech.edu", TEAL_D),
        ("CAUTION", "imdb.com", CORAL),
    ]
    y_s = 2.68
    for badge, dom, col in srcs_demo:
        ax.text(5.38, y_s, badge, color=col, fontsize=7.5, fontweight="bold")
        ax.text(6.48, y_s, dom, color="#F4ECE2", fontsize=8.4)
        ax.text(9.12, y_s, "Verify ↗", color=CORAL, fontsize=7.5, fontweight="bold", ha="right")
        y_s -= 0.56

    plt.tight_layout(pad=0.1)
    fig.savefig(ASSET_DIR / "wikiguard_popup_preview.png", dpi=300, facecolor=BG_DARK)
    plt.close(fig)


def make_live_app_showcase() -> None:
    """Crisp 300-DPI editorial browser frame showing our deployed WikiGuard live app (Slide 13)."""
    fig, ax = plt.subplots(figsize=(7.3, 4.9))
    fig.patch.set_facecolor(BG_LIGHT)
    ax.set_facecolor(BG_LIGHT)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    # Browser frame
    ax.add_patch(FancyBboxPatch((0.25, 0.25), 9.5, 6.7, boxstyle="round,pad=0.10,rounding_size=0.28",
                                fc=FOREST, ec="#2A4434", lw=1.8))
    # Top Cream Navbar strip inside browser frame
    ax.add_patch(FancyBboxPatch((0.25, 6.08), 9.5, 0.87, boxstyle="round,pad=0.10,rounding_size=0.28", fc="#F4ECE2", ec="none"))
    ax.add_patch(Rectangle((0.15, 5.98), 9.70, 0.40, fc="#F4ECE2", ec="none"))
    ax.text(0.65, 6.48, "◆ WikiGuard", color=FOREST, fontsize=11.5, fontweight="bold", style="italic", fontfamily="DejaVu Serif", va="center")
    ax.add_patch(FancyBboxPatch((3.25, 6.26), 3.30, 0.44, boxstyle="round,pad=0.03,rounding_size=0.15", fc="#E6DDD0", ec="#D5C9B8", lw=1))
    ax.text(4.90, 6.48, "wikiguard-ma301.vercel.app", color="#546458", fontsize=8.2, fontweight="bold", ha="center", va="center")
    ax.add_patch(FancyBboxPatch((7.05, 6.24), 2.40, 0.48, boxstyle="round,pad=0.03,rounding_size=0.16", fc=FOREST, ec="none"))
    ax.text(7.30, 6.48, "Search article", color="#A8B8AD", fontsize=8.0, va="center")
    ax.text(9.20, 6.48, "Q", color=CORAL, fontsize=8.5, fontweight="bold", ha="right", va="center")

    # Section title + 5 Live Wikipedia Feed Tabs
    ax.text(0.65, 5.52, "Live article check", color="#F4ECE2", fontsize=16, fontweight="bold", style="italic", fontfamily="DejaVu Serif")
    ax.text(9.35, 5.54, "Synced live · Wikipedia API", color=CORAL, fontsize=8.0, fontweight="bold", ha="right")

    tabs = [("Trending Now", True), ("Homepage Featured", False), ("In the News", False), ("Edited Right Now", False), ("Open Only", False)]
    tx = 0.65
    for lbl, active in tabs:
        tw = 0.095 * len(lbl) + 0.34
        fc = CORAL if active else FOREST_CARD
        tc = FOREST if active else "#F4ECE2"
        ax.add_patch(FancyBboxPatch((tx, 4.78), tw, 0.40, boxstyle="round,pad=0.02,rounding_size=0.20", fc=fc, ec=FOREST_BDR, lw=0.9))
        ax.text(tx + tw / 2, 4.98, lbl, color=tc, fontsize=6.8, fontweight="bold", ha="center", va="center")
        tx += tw + 0.10

    # 4 Live Feed Cards Row
    cards = [
        ("King (2026 film)", "618K views", "55.9 KB", "Protected", False),
        ("Avengers: Doomsday", "433K views", "198.4 KB", "Protected", False),
        ("Saturday night special", "346K views", "18.4 KB", "Open Page", True),
        ("Cédric Doumbé", "308K views", "58.7 KB", "Open Page", True),
    ]
    cx = 0.65
    for title, views, sz, st, is_open in cards:
        ax.add_patch(FancyBboxPatch((cx, 0.72), 2.04, 3.72, boxstyle="round,pad=0.05,rounding_size=0.18",
                                    fc=FOREST_CARD, ec=FOREST_BDR, lw=1.1))
        ax.add_patch(FancyBboxPatch((cx + 0.12, 3.22), 1.80, 1.05, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc="#1A2B20", ec="none"))
        ax.add_patch(Circle((cx + 1.02, 3.74), 0.34, fc="#3E352B", ec=CORAL if is_open else TEAL_D, lw=1.5))
        ax.text(cx + 0.12, 2.86, "TRENDING LIVE", color=CORAL if is_open else "#A8B8AD", fontsize=6.2, fontweight="bold")
        short_t = title if len(title) <= 17 else title[:16] + "…"
        ax.text(cx + 0.12, 2.46, short_t, color="#F4ECE2", fontsize=8.0, fontweight="bold")
        ax.text(cx + 0.12, 1.96, views, color="#A8B8AD", fontsize=7.4)
        ax.text(cx + 0.12, 1.62, sz, color="#F4ECE2", fontsize=7.6, fontweight="bold")
        ax.text(cx + 0.12, 1.04, st, color=CORAL if is_open else "#67D5D0", fontsize=7.4, fontweight="bold")
        cx += 2.22

    plt.tight_layout(pad=0.1)
    fig.savefig(ASSET_DIR / "wikiguard_live_app_showcase.png", dpi=300, facecolor=BG_LIGHT)
    plt.close(fig)


def main() -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    res = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    render_light_charts(res)
    make_seigenthaler_visual()
    make_toaster_hoax_visual()
    make_popup_preview_visual()
    make_live_app_showcase()
    print("Rendered 2 light charts + 4 new editorial case/app visuals!")


if __name__ == "__main__":
    main()

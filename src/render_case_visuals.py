"""
Renders 2 clean, minimal Atelier-toned editorial visuals for our 17-slide deck:
  1. case_pakistan_edit_war.png — Minimalist Wikipedia article card mockup for Case Study 1
     (Pakistan: 362 KB, 36 edits, 16 undone edits in 30 days -> locked with semi-protection).
  2. visual_api_pipeline.png — Clean 3-step visual diagram showing how our Python script
     collected 100 live Vital Articles from Wikipedia's free public API.
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = PROJECT_ROOT / "presentation" / "assets"

BG_DARK = "#2E1208"
BG_DARK_OUT = "#3B180B"
BG_LIGHT = "#E9DFD4"
ESPRESSO = "#3B1D0E"
CREAM = "#F2E7DB"
SAND = "#D2BFAD"
TEAL = "#36B5B0"
TEAL_L = "#248784"
TERRA = "#E07A5F"
TERRA_L = "#B85032"
GOLD = "#E8A855"
BORDER_D = "#5C3625"


def make_pakistan_case_visual() -> None:
    """Clean editorial mockup of the real 'Pakistan' article case study on dark espresso."""
    fig, ax = plt.subplots(figsize=(6.2, 4.7))
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    # Article browser window frame
    win = FancyBboxPatch((0.4, 0.5), 9.2, 6.6, boxstyle="round,pad=0.12,rounding_size=0.3",
                         fc="#F5EEE6", ec=BORDER_D, lw=1.6)
    ax.add_patch(win)

    # Top browser header strip
    top_bar = FancyBboxPatch((0.4, 6.25), 9.2, 0.85, boxstyle="round,pad=0.12,rounding_size=0.3",
                             fc=ESPRESSO, ec="none")
    ax.add_patch(top_bar)
    # Square off bottom of top bar
    ax.add_patch(Rectangle((0.28, 6.13), 9.44, 0.42, fc=ESPRESSO, ec="none"))

    # Three minimal dots + URL text
    for i, c in enumerate([TERRA, GOLD, TEAL]):
        ax.add_patch(Circle((0.85 + i * 0.36, 6.66), 0.10, fc=c, ec="none"))
    ax.text(2.1, 6.65, "en.wikipedia.org/wiki/Pakistan", color=CREAM, fontsize=10,
            va="center", fontfamily="DejaVu Sans", fontweight="bold")

    # Lock badge top-right of browser bar
    lock_pill = FancyBboxPatch((7.05, 6.42), 2.35, 0.46, boxstyle="round,pad=0.04,rounding_size=0.22",
                               fc=TEAL_L, ec="none")
    ax.add_patch(lock_pill)
    ax.text(8.22, 6.65, "LOCKED PAGE", color="white", fontsize=8.8, fontweight="bold",
            ha="center", va="center", fontfamily="DejaVu Sans")

    # Article title + size badge inside mock page
    ax.text(0.85, 5.55, "Pakistan", color=ESPRESSO, fontsize=22, fontweight="bold", fontfamily="DejaVu Serif")
    ax.text(0.85, 5.02, "Real article from our 100-page dataset  |  362 KB (largest page)",
            color="#6E5241", fontsize=9.8, fontfamily="DejaVu Sans")

    # Subtle mock article text lines
    for y_line, w_line in [(4.48, 7.8), (4.14, 7.2), (3.80, 5.6)]:
        ax.add_patch(FancyBboxPatch((0.85, y_line), w_line, 0.14, boxstyle="round,pad=0.01,rounding_size=0.06",
                                    fc="#DDD0C2", ec="none"))

    # Edit activity visual block (3 mini stat boxes inside article card)
    stats_cards = [
        (0.85, "36", "Edits in\n30 Days", ESPRESSO),
        (3.75, "16", "Edits Undone\n(44% Reverts)", TERRA_L),
        (6.65, "0", "Anon Edits\nAfter Lock", TEAL_L),
    ]
    for x0, big, lbl, col in stats_cards:
        cbox = FancyBboxPatch((x0, 1.35), 2.55, 2.05, boxstyle="round,pad=0.06,rounding_size=0.2",
                              fc="#E9DFD4", ec="#C8B7A6", lw=1.1)
        ax.add_patch(cbox)
        ax.text(x0 + 1.275, 2.75, big, color=col, fontsize=26, fontweight="bold",
                ha="center", va="center", fontfamily="DejaVu Sans")
        ax.text(x0 + 1.275, 1.85, lbl, color=ESPRESSO, fontsize=9.5, fontweight="bold",
                ha="center", va="center", fontfamily="DejaVu Sans", linespacing=1.2)

    # Bottom caption inside browser window
    ax.text(5.0, 0.85, "High traffic attracts arguments and bad edits so moderators locked it",
            color="#5C4030", fontsize=9.5, ha="center", va="center", style="italic")

    plt.tight_layout(pad=0.2)
    fig.savefig(ASSET_DIR / "case_pakistan_edit_war.png", dpi=300, facecolor=BG_DARK)
    plt.close(fig)


def make_api_pipeline_visual() -> None:
    """Clean 3-step visual pipeline for Slide 4 (how live Wikipedia data was collected)."""
    fig, ax = plt.subplots(figsize=(11.6, 2.35))
    fig.patch.set_facecolor(BG_DARK_OUT)
    ax.set_facecolor(BG_DARK_OUT)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 2.5)
    ax.axis("off")

    steps = [
        (0.2, "STEP 01", "Wikipedia Public API", "Connected live to 999\nLevel-3 Vital Articles", TEAL),
        (4.35, "STEP 02", "Fair Random Pick", "Picked 100 pages using\nfixed seed 42 (no bias)", GOLD),
        (8.5, "STEP 03", "30-Day Edit History", "Counted size, edits, editors\nundone edits and lock status", TERRA),
    ]
    for x0, tag, title, desc, col in steps:
        box = FancyBboxPatch((x0, 0.25), 3.3, 2.0, boxstyle="round,pad=0.08,rounding_size=0.22",
                             fc=BG_DARK, ec=BORDER_D, lw=1.3)
        ax.add_patch(box)
        ax.add_patch(Circle((x0 + 3.0, 1.98), 0.09, fc=col, ec="none"))
        ax.text(x0 + 0.25, 1.92, tag, color=col, fontsize=9.5, fontweight="bold", fontfamily="DejaVu Sans")
        ax.text(x0 + 0.25, 1.42, title, color=CREAM, fontsize=13, fontweight="bold", fontfamily="DejaVu Sans")
        ax.text(x0 + 0.25, 0.72, desc, color=SAND, fontsize=9.8, fontfamily="DejaVu Sans", linespacing=1.3)

    # Clean arrows between boxes
    for x_arr in [3.62, 7.77]:
        arr = FancyArrowPatch((x_arr, 1.25), (x_arr + 0.60, 1.25),
                              arrowstyle="-|>,head_length=8,head_width=5", color=TEAL, lw=2.2)
        ax.add_patch(arr)

    plt.tight_layout(pad=0.1)
    fig.savefig(ASSET_DIR / "visual_api_pipeline.png", dpi=300, facecolor=BG_DARK_OUT)
    plt.close(fig)


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    make_pakistan_case_visual()
    make_api_pipeline_visual()
    print("Rendered 2 minimal editorial case-study visuals!")


if __name__ == "__main__":
    main()

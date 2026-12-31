"""
MA301 — Probability and Statistics (Complex Computing Problem)
17-Slide Presentation Styled in the EXACT Xotoe-Inspired Neo-Brutalist Theme
of Our Deployed WikiGuard Website (https://wikiguard-ma301.vercel.app)

Palette (100% matched to wikimedia_ccp/web/styles.css):
  Hero & Footer Orange : #FF6B2B (with subtle 48px dark grid)
  Camel Sand           : #F7E9D7
  Pure White           : #FFFFFF
  Ink Black            : #111111 (crisp 1.8–2.2pt borders + hard offset shadows)
  Accent Yellow        : #FFD000
  Muted Ink            : #555555

5-Member Group Structure (1 Home + 15 Content Slides + 1 Ending = 17 Slides):
  - Slide  1     : Home Hero (Orange Grid + Lock smart + White Globe Badge + Yellow Stamp + Cloud)
  - Slides 2–4   : Member 1 — Project Intro, Problem Quote, NCEAC Complexity & Live API Data
  - Slides 5–7   : Member 2 — Why Edit Storms Hurt (Lectures 1–8 Graphs: Skew, Risk & Bursts)
  - Slides 8–10  : Member 3 — Famous Real Cases & Quotes (Seigenthaler 2005, Toaster Hoax, Live Cases)
  - Slides 11–13 : Member 4 — Stat Proof & Live Solution (CLT/CI/9-Step Z-Test, OLS/Rule, WikiGuard App)
  - Slides 14–16 : Member 5 — Live Trust Check Demo, Final Conclusion & Exact Sources + AI-Use Note
  - Slide  17    : Ending Thank You / Any Questions Slide (Orange Grid + Yellow Giant Accent + Cloud)

Usage:
    python src/build_presentation.py
"""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = PROJECT_ROOT / "outputs" / "analysis_results.json"
CHART_DIR = PROJECT_ROOT / "presentation" / "charts"
ASSET_DIR = PROJECT_ROOT / "presentation" / "assets"
PRES_DIR = PROJECT_ROOT / "presentation"
PPTX_PATH = PRES_DIR / "MA301_CCP_WikiGuard_Final_Presentation.pptx"

# Exact WikiGuard Website (Xotoe Neo-Brutalist) Color Palette
ORANGE = RGBColor(0xFF, 0x6B, 0x2B)
ORANGE_DARK = RGBColor(0xD9, 0x4F, 0x14)
CAMEL = RGBColor(0xF7, 0xE9, 0xD7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x11, 0x11, 0x11)
MUTED = RGBColor(0x55, 0x55, 0x55)
YELLOW = RGBColor(0xFF, 0xD0, 0x00)
HAIRLINE = RGBColor(0xDD, 0xD0, 0xBE)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_SLIDES = 17

# Website Font Stack: Fraunces Italic Serif -> Georgia Bold Italic, Plus Jakarta Sans -> Segoe UI, JetBrains Mono -> Consolas
SERIF_DISPLAY = "Georgia"
BODY_FONT = "Segoe UI"
TAG_FONT = "Consolas"


def set_bg(slide, color: RGBColor) -> None:
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, SLIDE_H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()


def set_orange_grid_bg(slide) -> None:
    grid_img = ASSET_DIR / "hero_orange_grid.png"
    if grid_img.exists():
        slide.shapes.add_picture(str(grid_img), Inches(0), Inches(0), width=SLIDE_W, height=SLIDE_H)
    else:
        set_bg(slide, ORANGE)


def set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def add_neo_pill(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    fill_color: RGBColor,
    text_color: RGBColor,
    font_size: float = 10.0,
    bold: bool = True,
    shadow: float = 0.045,
) -> None:
    if shadow > 0:
        sh_bg = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(left + shadow),
            Inches(top + shadow),
            Inches(width),
            Inches(height),
        )
        sh_bg.adjustments[0] = 0.5
        sh_bg.fill.solid()
        sh_bg.fill.fore_color.rgb = INK
        sh_bg.line.fill.background()

    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    sh.adjustments[0] = 0.5
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    sh.line.color.rgb = INK
    sh.line.width = Pt(1.8)

    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.08)
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = TAG_FONT if bold else BODY_FONT
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = text_color


def add_bottom_left_cloud(
    slide,
    lead_name: str = "Noman Arshad (F2025-CS-006)",
    team_line: str = "Member 2  |  Member 3  |  Member 4  |  Member 5",
) -> None:
    cloud_png = ASSET_DIR / "bottom_left_cloud.png"
    if cloud_png.exists():
        slide.shapes.add_picture(str(cloud_png), Inches(0.0), Inches(5.38), width=Inches(5.45))

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(6.04), Inches(4.70), Inches(1.25))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "PRESENTED BY"
    r0.font.name = TAG_FONT
    r0.font.size = Pt(10.0)
    r0.font.bold = True
    r0.font.underline = True
    r0.font.color.rgb = ORANGE_DARK

    p1 = tf.add_paragraph()
    p1.space_before = Pt(4)
    r1 = p1.add_run()
    r1.text = lead_name
    r1.font.name = SERIF_DISPLAY
    r1.font.bold = True
    r1.font.italic = True
    r1.font.size = Pt(14.5)
    r1.font.color.rgb = INK

    p2 = tf.add_paragraph()
    p2.space_before = Pt(3)
    r2 = p2.add_run()
    r2.text = team_line
    r2.font.name = BODY_FONT
    r2.font.size = Pt(9.8)
    r2.font.color.rgb = MUTED


def add_header(
    slide,
    camel_bg: bool,
    step_tag: str,
    title: str,
    speaker_label: str,
    slide_num: int,
    topic_pill: str | None = None,
) -> None:
    """Alternates Camel Sand (#F7E9D7) and Pure White (#FFFFFF) slides matching website sections."""
    set_bg(slide, CAMEL if camel_bg else WHITE)

    eb = slide.shapes.add_textbox(Inches(0.65), Inches(0.36), Inches(8.0), Inches(0.28))
    er = eb.text_frame.paragraphs[0].add_run()
    er.text = step_tag
    er.font.name = TAG_FONT
    er.font.size = Pt(11)
    er.font.bold = True
    er.font.color.rgb = ORANGE_DARK

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.66), Inches(12.0), Inches(0.74))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    r = tf.paragraphs[0].add_run()
    r.text = title
    r.font.name = SERIF_DISPLAY
    r.font.bold = True
    r.font.italic = True
    r.font.underline = True
    r.font.size = Pt(28.5)
    r.font.color.rgb = INK

    # Bottom-right slide counter only
    fn = slide.shapes.add_textbox(Inches(11.55), Inches(7.02), Inches(1.13), Inches(0.28))
    fnp = fn.text_frame.paragraphs[0]
    fnp.alignment = PP_ALIGN.RIGHT
    fnr = fnp.add_run()
    fnr.text = f"{slide_num:02d} / {TOTAL_SLIDES:02d}"
    fnr.font.name = TAG_FONT
    fnr.font.size = Pt(9.8)
    fnr.font.bold = True
    fnr.font.color.rgb = INK


def add_neo_card(
    slide,
    camel_bg: bool,
    left: float,
    top: float,
    width: float,
    height: float,
    tag: str,
    heading: str,
    body: str,
    big_num: str | None = None,
    badge_color: RGBColor = ORANGE,
    card_override: RGBColor | None = None,
) -> None:
    """Signature Xotoe Neo-Brutalist card: solid fill + 1.8pt #111111 border + hard offset #111111 shadow."""
    card_bg = card_override if card_override is not None else (WHITE if camel_bg else CAMEL)

    # Hard offset black shadow
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left + 0.06),
        Inches(top + 0.06),
        Inches(width),
        Inches(height),
    )
    sh.adjustments[0] = 0.04
    sh.fill.solid()
    sh.fill.fore_color.rgb = INK
    sh.line.fill.background()

    # Main crisp bordered card
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    box.adjustments[0] = 0.04
    box.fill.solid()
    box.fill.fore_color.rgb = card_bg
    box.line.color.rgb = INK
    box.line.width = Pt(1.8)

    # Top-right accent dot with black ink outline
    dot = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(left + width - 0.34), Inches(top + 0.18), Inches(0.15), Inches(0.15)
    )
    dot.fill.solid()
    dot.fill.fore_color.rgb = badge_color
    dot.line.color.rgb = INK
    dot.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(Inches(left + 0.28), Inches(top + 0.20), Inches(width - 0.58), Inches(height - 0.34))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    first_used = False
    if tag:
        rk = tf.paragraphs[0].add_run()
        rk.text = tag
        rk.font.name = TAG_FONT
        rk.font.size = Pt(11)
        rk.font.bold = True
        rk.font.underline = True
        rk.font.color.rgb = ORANGE_DARK if badge_color in (ORANGE, YELLOW) else INK
        first_used = True

    if big_num:
        pv = tf.add_paragraph() if first_used else tf.paragraphs[0]
        pv.space_before = Pt(2 if first_used else 0)
        rv = pv.add_run()
        rv.text = big_num
        rv.font.name = SERIF_DISPLAY
        rv.font.bold = True
        rv.font.italic = True
        rv.font.size = Pt(31)
        rv.font.color.rgb = ORANGE_DARK if badge_color == ORANGE else INK
        first_used = True

    if heading:
        ph = tf.add_paragraph() if first_used else tf.paragraphs[0]
        ph.space_before = Pt(4 if first_used else 0)
        rh = ph.add_run()
        rh.text = heading
        rh.font.name = SERIF_DISPLAY
        rh.font.bold = True
        rh.font.italic = True
        rh.font.size = Pt(15.6 if not big_num else 13.8)
        rh.font.color.rgb = INK
        first_used = True

    if body:
        pb = tf.add_paragraph() if first_used else tf.paragraphs[0]
        pb.space_before = Pt(5)
        pb.line_spacing = 1.22
        rb = pb.add_run()
        rb.text = body
        rb.font.name = BODY_FONT
        rb.font.size = Pt(11.8)
        rb.font.color.rgb = MUTED


def add_visual_frame(
    slide, camel_bg: bool, img_path: Path, left: float = 0.65, top: float = 1.56, width: float = 7.55, height: float = 5.05
) -> None:
    card_bg = WHITE if camel_bg else CAMEL

    # Hard offset black shadow
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left + 0.065),
        Inches(top + 0.065),
        Inches(width),
        Inches(height),
    )
    sh.adjustments[0] = 0.03
    sh.fill.solid()
    sh.fill.fore_color.rgb = INK
    sh.line.fill.background()

    frame = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    frame.adjustments[0] = 0.03
    frame.fill.solid()
    frame.fill.fore_color.rgb = card_bg
    frame.line.color.rgb = INK
    frame.line.width = Pt(1.8)

    pad_x, pad_y = 0.14, 0.12
    pic = slide.shapes.add_picture(str(img_path), Inches(left + pad_x), Inches(top + pad_y), width=Inches(width - 2 * pad_x))
    if pic.height > Inches(height - 2 * pad_y):
        scale = float(Inches(height - 2 * pad_y)) / float(pic.height)
        pic.height = int(pic.height * scale)
        pic.width = int(pic.width * scale)
    pic.left = int(Inches(left) + (Inches(width) - pic.width) / 2)
    pic.top = int(Inches(top) + (Inches(height) - pic.height) / 2)


def build_deck(res: dict) -> None:
    PRES_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    de = res["descriptive"]["edits_30d"]

    # =======================================================================
    # SLIDE 1 — HOME HERO (Exact Xotoe Orange Grid + Lock smart + Globe Badge)
    # =======================================================================
    s1 = prs.slides.add_slide(blank)
    set_orange_grid_bg(s1)

    # Top hairline navbar strip (exact match to website navbar)
    nav_line = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.76), SLIDE_W, Inches(0.025))
    nav_line.fill.solid()
    nav_line.fill.fore_color.rgb = INK
    nav_line.line.fill.background()

    brand_tb = s1.shapes.add_textbox(Inches(0.65), Inches(0.18), Inches(3.2), Inches(0.45))
    br_r = brand_tb.text_frame.paragraphs[0].add_run()
    br_r.text = "◆ WikiGuard"
    br_r.font.name = SERIF_DISPLAY
    br_r.font.bold = True
    br_r.font.italic = True
    br_r.font.size = Pt(20)
    br_r.font.color.rgb = INK

    nav_mid = s1.shapes.add_textbox(Inches(4.2), Inches(0.26), Inches(5.3), Inches(0.32))
    nm_p = nav_mid.text_frame.paragraphs[0]
    nm_p.alignment = PP_ALIGN.CENTER
    nm_r = nm_p.add_run()
    nm_r.text = "HOME     RISKS     CASES     SOLUTION"
    nm_r.font.name = TAG_FONT
    nm_r.font.size = Pt(10.0)
    nm_r.font.bold = True
    nm_r.font.color.rgb = INK

    add_neo_pill(s1, 10.15, 0.19, 2.52, 0.38, "MA301  |  FALL 2026", WHITE, INK, font_size=9.2, bold=True, shadow=0.04)

    # Website-exact Hero Globe Badge on the right
    hero_img = ASSET_DIR / "hero_wikipedia_stoneware.png"
    if hero_img.exists():
        s1.shapes.add_picture(str(hero_img), Inches(6.95), Inches(0.95), height=Inches(5.85))

    # Left Hero Giant Italic Serif Title: "Lock" (#111111) + "smart" (#FFD000 with #111111 hard shadow!)
    t_lock = s1.shapes.add_textbox(Inches(0.65), Inches(1.00), Inches(5.8), Inches(1.35))
    rl = t_lock.text_frame.paragraphs[0].add_run()
    rl.text = "Lock"
    rl.font.name = SERIF_DISPLAY
    rl.font.bold = True
    rl.font.italic = True
    rl.font.size = Pt(82)
    rl.font.color.rgb = INK

    t_smart_sh = s1.shapes.add_textbox(Inches(0.71), Inches(2.16), Inches(5.8), Inches(1.35))
    rs_sh = t_smart_sh.text_frame.paragraphs[0].add_run()
    rs_sh.text = "smart"
    rs_sh.font.name = SERIF_DISPLAY
    rs_sh.font.bold = True
    rs_sh.font.italic = True
    rs_sh.font.size = Pt(82)
    rs_sh.font.color.rgb = INK

    t_smart = s1.shapes.add_textbox(Inches(0.65), Inches(2.10), Inches(5.8), Inches(1.35))
    rs = t_smart.text_frame.paragraphs[0].add_run()
    rs.text = "smart"
    rs.font.name = SERIF_DISPLAY
    rs.font.bold = True
    rs.font.italic = True
    rs.font.size = Pt(82)
    rs.font.color.rgb = YELLOW

    sub1 = s1.shapes.add_textbox(Inches(0.68), Inches(3.56), Inches(5.85), Inches(0.75))
    stf1 = sub1.text_frame
    stf1.word_wrap = True
    sr1 = stf1.paragraphs[0].add_run()
    sr1.text = "When Should Wikipedia Lock an Article?"
    sr1.font.name = SERIF_DISPLAY
    sr1.font.bold = True
    sr1.font.italic = True
    sr1.font.size = Pt(18.5)
    sr1.font.color.rgb = INK

    p_sub2 = stf1.add_paragraph()
    p_sub2.space_before = Pt(4)
    sr2 = p_sub2.add_run()
    sr2.text = "A live MA301 data study and Wikipedia trust checker."
    sr2.font.name = BODY_FONT
    sr2.font.size = Pt(13.0)
    sr2.font.bold = True
    sr2.font.color.rgb = INK

    add_neo_pill(s1, 0.68, 4.46, 4.45, 0.44, "LIVE SITE  |  wikiguard-ma301.vercel.app", WHITE, INK, font_size=9.8, bold=True, shadow=0.05)

    add_bottom_left_cloud(
        s1,
        lead_name="Noman Arshad (F2025-CS-006)",
        team_line="Member 2  |  Member 3  |  Member 4  |  Member 5",
    )

    br = s1.shapes.add_textbox(Inches(8.1), Inches(7.02), Inches(4.58), Inches(0.30))
    brp = br.text_frame.paragraphs[0]
    brp.alignment = PP_ALIGN.RIGHT
    brr = brp.add_run()
    brr.text = "Submitted to Dr. Muhammad Mumtaz  |  Dec 2026"
    brr.font.name = TAG_FONT
    brr.font.size = Pt(9.2)
    brr.font.bold = True
    brr.font.color.rgb = INK

    set_notes(
        s1,
        "Home Slide (not counted in the 15 member slides): Introduce WikiGuard, styled identically to our live Vercel website "
        "(wikiguard-ma301.vercel.app) built by our 5-member MA301 group.",
    )

    # =======================================================================
    # MEMBER 1 (Slides 2–4): Introducing the Project, Complexity & Live Data
    # =======================================================================

    # SLIDE 2 (CAMEL): What Is Our Project & Core Quote
    s2 = prs.slides.add_slide(blank)
    add_header(s2, True, "01 / PROJECT OVERVIEW", "Can You Trust an Open Encyclopedia?", "MEMBER 1  |  INTRO", 2, "The Core Problem")
    add_neo_card(
        s2, True, 0.65, 1.60, 5.82, 4.98,
        "THE TRUST GAP", "Anyone Can Edit Wikipedia",
        "Wikipedia locks some famous pages after vandalism hits, but thousands of articles remain open to anonymous edits right now.\n\nIf admins lock too early good volunteers get blocked. If they wait too long readers trust fake or changed facts.\n\nOur live study: 100 Vital Articles  |  753 edits  |  47 open pages.",
        badge_color=ORANGE,
    )
    add_neo_card(
        s2, True, 6.86, 1.60, 5.82, 2.36,
        "GUIDING QUOTE", '"An ounce of prevention is worth a pound of cure."',
        "Benjamin Franklin. Locking risky pages early beats fixing vandalism after millions read it.",
        badge_color=YELLOW, card_override=YELLOW,
    )
    add_neo_card(
        s2, True, 6.86, 4.22, 5.82, 2.36,
        "OUR GOAL", "Math Rule + Live Website",
        "We studied 100 live Vital Articles using MA301 stats and built WikiGuard so anyone can check lock risk, recent editors and real sources live.",
        badge_color=INK,
    )
    set_notes(s2, "Member 1 (Slide 1/3): Explain the main purpose of our project, quote Benjamin Franklin, and introduce our stats study + live WikiGuard site.")

    # SLIDE 3 (WHITE): Why This Is a Complex Problem (NCEAC CCP)
    s3 = prs.slides.add_slide(blank)
    add_header(s3, False, "02 / NCEAC COMPLEXITY", "Why This Problem Is Complex", "MEMBER 1  |  INTRO", 3, "CCP Guidelines")
    add_neo_card(
        s3, False, 0.65, 1.68, 3.78, 4.86,
        "DEPTH OF KNOWLEDGE", "7 Class Topics Combined",
        "We used descriptive stats, conditional probability, Bayes, Poisson, CLT with FPC, 95% confidence intervals, 9-step Z-testing and linear regression together.",
        badge_color=ORANGE,
    )
    add_neo_card(
        s3, False, 4.77, 1.68, 3.78, 4.86,
        "DEPTH OF ANALYSIS", "Models Tested Not Guessed",
        "We tested whether Poisson and Normal actually fit Wikipedia edits. Both failed so we proved edits arrive in sudden clusters instead of steady random drops.",
        badge_color=YELLOW,
    )
    add_neo_card(
        s3, False, 8.89, 1.68, 3.78, 4.86,
        "REAL TRADE-OFFS", "Three Groups to Balance",
        "Readers need true facts, newcomers want open access and volunteer admins have limited time. Clear numbers balance all three.",
        badge_color=INK,
    )
    set_notes(s3, "Member 1 (Slide 2/3): Covers the NCEAC CCP complexity requirements from CCP_Guidelines_MA301.pdf.")

    # SLIDE 4 (CAMEL): How We Collected Live Wikipedia Data
    s4 = prs.slides.add_slide(blank)
    add_header(s4, True, "03 / LIVE DATA METHOD", "100 Live Vital Articles via API", "MEMBER 1  |  INTRO", 4, "MediaWiki API")
    add_neo_card(
        s4, True, 0.65, 1.56, 3.78, 2.28,
        "FAIR RANDOM PICK", "From 999 Vital Articles",
        "Picked without replacement using seed 42 so there is zero bias (n/N = 10% > 5% so FPC applies).",
        big_num="100", badge_color=ORANGE,
    )
    add_neo_card(
        s4, True, 4.77, 1.56, 3.78, 2.28,
        "30-DAY WINDOW", "Total Edits Checked",
        "Real edit logs from Nov 26 to Dec 26 2026 via en.wikipedia.org/w/api.php.",
        big_num="753", badge_color=YELLOW, card_override=YELLOW,
    )
    add_neo_card(
        s4, True, 8.89, 1.56, 3.78, 2.28,
        "LOCKED VS OPEN", "Balanced Split",
        "53 already protected and 47 open pages, with 89 undone edits and 33 anonymous edits.",
        big_num="53 / 47", badge_color=INK,
    )
    pipe_img = ASSET_DIR / "visual_api_pipeline.png"
    if pipe_img.exists():
        s4.shapes.add_picture(str(pipe_img), Inches(0.65), Inches(4.14), width=Inches(12.03))
    set_notes(s4, "Member 1 (Slide 3/3): Explain our Python API collector (collect_wikipedia_data.py): N=999, n=100, seed=42, FPC=0.9491.")

    # =======================================================================
    # MEMBER 2 (Slides 5–7): Why Edit Storms Are Harmful (Lectures 1–8 Graphs)
    # =======================================================================

    # SLIDE 5 (WHITE): Extreme Skew & Setting the Storm Cutoff (Lectures 1–3)
    s5 = prs.slides.add_slide(blank)
    add_header(s5, False, "04 / WHY IT HURTS (LECTURES 1 TO 3)", "Most Pages Stay Quiet but Few Explode", "MEMBER 2  |  RISKS", 5, "Skew & Quartiles")
    add_visual_frame(s5, False, CHART_DIR / "c02_edits_hist_light.png", 0.65, 1.56, 7.65, 5.02)
    add_neo_card(
        s5, False, 8.58, 1.56, 4.10, 1.54,
        "HEAVY RIGHT SKEW", f"Mean {de['mean_AM']:.2f} vs Med 5",
        "Most pages get 2 to 5 edits, yet spikes reach Ali (85) and Pakistan (36).",
        badge_color=ORANGE,
    )
    add_neo_card(
        s5, False, 8.58, 3.30, 4.10, 1.54,
        "WILD SPREAD & RULE", f"CV = {de['CV_pct']:.1f}%",
        "Over 2× the spread of article size (64.2%). AM ≥ GM ≥ HM holds on all variables.",
        badge_color=INK,
    )
    add_neo_card(
        s5, False, 8.58, 5.04, 4.10, 1.54,
        "STORM CUTOFF (Q3 = 9)", "Edit Storm = 10+ Edits",
        "75% of pages stay below 10 edits so 10+ edits marks the risky top 24%.",
        badge_color=YELLOW, card_override=YELLOW,
    )
    set_notes(s5, "Member 2 (Slide 1/3): Extreme right skew (CV = 139.6%, Q3 = 9 edits), Sturges k = 8, AM >= GM >= HM verified.")

    # SLIDE 6 (CAMEL): Conditional Probability & Protection Effect (Lectures 5–6)
    s6 = prs.slides.add_slide(blank)
    add_header(s6, True, "05 / CONDITIONAL RISK (LECTURES 5 & 6)", "Big Open Pages Face Real Danger", "MEMBER 2  |  RISKS", 6, "Dependence & Bayes")
    add_visual_frame(s6, True, CHART_DIR / "c04_cond_storm_dark.png", 0.65, 1.56, 7.45, 5.02)
    add_neo_card(
        s6, True, 8.38, 1.56, 4.30, 1.54,
        "2.43× STORM RISK", "Size and Storms Are Linked",
        "P(Large and Storm) = 0.17 does not equal 0.50 × 0.24 = 0.12 so they are NOT independent.",
        badge_color=ORANGE,
    )
    add_neo_card(
        s6, True, 8.38, 3.30, 4.30, 1.54,
        "BAYES RULE (LEC 6)", "71% of Storms Hit Big Pages",
        "P(Large | Storm) = 17/24 = 70.8%. Over 7 in 10 storms hit above-median pages.",
        badge_color=INK,
    )
    add_neo_card(
        s6, True, 8.38, 5.04, 4.30, 1.54,
        "OPEN PAGE HARM", "48.9% vs 28.3% Undos",
        "Open pages get 42% more revert incidents and absorb 100% of all 33 anonymous edits!",
        badge_color=YELLOW, card_override=YELLOW,
    )
    set_notes(s6, "Member 2 (Slide 2/3): Large pages storm 2.43x more often; open pages get 48.9% vs 28.3% revert incidence and 100% of anonymous edits.")

    # SLIDE 7 (WHITE): Poisson Overdispersion Proof (Lecture 8)
    s7 = prs.slides.add_slide(blank)
    add_header(s7, False, "06 / POISSON TEST (LECTURE 8)", "Vandalism Hits in Sudden Clusters", "MEMBER 2  |  RISKS", 7, "Poisson Fit Check")
    add_visual_frame(s7, False, CHART_DIR / "c06_poisson_light.png", 0.65, 1.56, 7.65, 5.02)
    add_neo_card(
        s7, False, 8.58, 1.56, 4.10, 2.38,
        "VARIANCE VS MEAN", "14.7× Overdispersion",
        "A smooth random Poisson model needs Variance = Mean (7.53). Real variance is 110.55!",
        big_num="14.7×", badge_color=ORANGE, card_override=YELLOW,
    )
    add_neo_card(
        s7, False, 8.58, 4.20, 4.10, 2.38,
        "WHY THIS IS HARMFUL", "Trouble Explodes Fast",
        "Poisson guessed 0.01 extreme 20+ edit pages when 7 actually happened. Because edits cluster in bursts, waiting too late lets bad info spread.",
        badge_color=INK,
    )
    set_notes(s7, "Member 2 (Slide 3/3): Var/Mean = 14.68x overdispersion disproves Poisson(7.53) and proves bursty clustering.")

    # =======================================================================
    # MEMBER 3 (Slides 8–10): Famous Real-World Cases + Our Live Dataset Cases
    # =======================================================================

    # SLIDE 8 (CAMEL): Famous Case Study 1 — John Seigenthaler (2005, USA Today)
    s8 = prs.slides.add_slide(blank)
    add_header(s8, True, "07 / FAMOUS CASE STUDY 1", "The 2005 Seigenthaler Hoax", "MEMBER 3  |  CASES", 8, "USA Today (2005)")
    add_visual_frame(s8, True, ASSET_DIR / "case_seigenthaler.png", 0.65, 1.56, 7.25, 5.04)
    add_neo_card(
        s8, True, 8.18, 1.56, 4.50, 2.40,
        "WHAT HAPPENED", "Fake Accusation Live 132 Days",
        "In May 2005 an anonymous user posted a fake biography linking journalist John Seigenthaler Sr. to the Kennedy assassinations.\n\nIt stayed online unchecked for over four months.",
        badge_color=ORANGE,
    )
    add_neo_card(
        s8, True, 8.18, 4.20, 4.50, 2.40,
        "WHY IT CHANGED WIKIPEDIA", "Birth of Semi-Protection",
        "After his USA Today article exposed the damage, Wikipedia stopped anonymous users from creating pages and expanded semi-protection locks.",
        badge_color=INK,
    )
    set_notes(s8, "Member 3 (Slide 1/3): Real verified case study (John Seigenthaler, USA Today, Nov 29 2005).")

    # SLIDE 9 (WHITE): Famous Case Study 2 — Alan MacMasters Toaster Hoax (2012–2022)
    s9 = prs.slides.add_slide(blank)
    add_header(s9, False, "08 / FAMOUS CASE STUDY 2", "The 10-Year Fake Toaster Inventor", "MEMBER 3  |  CASES", 9, "BBC News (2022)")
    add_visual_frame(s9, False, ASSET_DIR / "case_toaster_hoax.png", 0.65, 1.56, 7.25, 5.04)
    add_neo_card(
        s9, False, 8.18, 1.56, 4.50, 2.40,
        "WHAT HAPPENED", "A Prank Fooled News & Books",
        "In 2012 a university student jokingly added his friend 'Alan MacMasters' as the 1893 toaster inventor.\n\nNewspapers, books and even the Bank of England £50 list copied it for 10 years!",
        badge_color=ORANGE,
    )
    add_neo_card(
        s9, False, 8.18, 4.20, 4.50, 2.40,
        "THE LESSON FOR READERS", "Always Check Real Sources",
        "As Wikipedia co-founder Jimmy Wales warned, readers should check the actual primary references behind an article instead of blindly trusting it.",
        badge_color=INK,
    )
    set_notes(s9, "Member 3 (Slide 2/3): Real verified BBC News case study (Marco Silva, Nov 2022) + Jimmy Wales BusinessWeek (2005) quote.")

    # SLIDE 10 (CAMEL): Our Own Live Dataset Case Studies
    s10 = prs.slides.add_slide(blank)
    add_header(s10, True, "09 / LIVE DATASET CASES", "Three Real Pages From Our Study", "MEMBER 3  |  CASES", 10, "Live Wikipedia Data")
    add_visual_frame(s10, True, ASSET_DIR / "case_pakistan_edit_war.png", 0.65, 1.56, 7.05, 5.04)
    add_neo_card(
        s10, True, 7.98, 1.56, 4.70, 2.40,
        "CASE A: ROCK MUSIC (OPEN!)", "203 KB  |  16 Edits  |  4 Undos",
        "Still unlocked today! Received anonymous edits and repeated reverts. A clear example of a page moderators should protect early.",
        badge_color=ORANGE, card_override=YELLOW,
    )
    add_neo_card(
        s10, True, 7.98, 4.20, 4.70, 2.40,
        "CASE B: MATH PROOF (SPARED!)", "47 KB  |  32 Edits  |  0 Undos",
        "32 edits came from ONE helpful editor cleaning up formulas with ZERO undos. Proves we must check reverts, not just raw edit counts!",
        badge_color=INK,
    )
    set_notes(s10, "Member 3 (Slide 3/3): Live 2026 Wikipedia dataset cases: Pakistan (locked), Rock music (open, Tier 1 lock), Mathematical proof (spared).")

    # =======================================================================
    # MEMBER 4 (Slides 11–13): Statistical Proof & Our Live WikiGuard Solution
    # =======================================================================

    # SLIDE 11 (WHITE): CLT, 95% Z-CI & 9-Step Z-Test (Lectures 10, 11, 13, 14)
    s11 = prs.slides.add_slide(blank)
    add_header(s11, False, "10 / STATISTICAL PROOF (LEC 10–14)", "9-Step Z-Test Rejects Safe Manual Limit", "MEMBER 4  |  SOLUTION", 11, "CLT · CI · Z-Test")
    add_visual_frame(s11, False, CHART_DIR / "c08_ztest_light.png", 0.65, 1.56, 7.45, 5.02)
    add_neo_card(
        s11, False, 8.38, 1.56, 4.30, 1.54,
        "CLT + FPC (n=100 ≥ 30)", "95% CI: 5.47 to 9.59",
        "Raw edits fail Normal (23.7% negative), but CLT makes the sample mean Normal (FPC: 5.57–9.49).",
        badge_color=INK,
    )
    add_neo_card(
        s11, False, 8.38, 3.30, 4.30, 1.54,
        "9-STEP TEST (H₀: μ ≤ 5)", "Z = +2.41  ⇒  Reject H₀",
        "Beats +1.645 cutoff at α = 0.05 (FPC Z = +2.54). Average traffic exceeds safe review!",
        badge_color=ORANGE, card_override=YELLOW,
    )
    add_neo_card(
        s11, False, 8.38, 5.04, 4.30, 1.54,
        "SMART SUBGROUP SPLIT", "Only Big Pages Overload",
        "Large pages fail (Z = +2.94) while short (Z = −0.53) and open (Z = +0.65) stay safe.",
        badge_color=INK,
    )
    set_notes(s11, "Member 4 (Slide 1/3): CLT + FPC, 95% Z-CI [5.47, 9.59], and Dr. Mumtaz's 9-step critical-region Z-test (Z = +2.41 > +1.645 -> Reject H0).")

    # SLIDE 12 (CAMEL): Correlation, OLS & 3-Tier Lock Rule (Lecture 12)
    s12 = prs.slides.add_slide(blank)
    add_header(s12, True, "11 / REGRESSION & LOCK RULE (LEC 12)", "Our 3-Tier Rule Cuts 42% of Undos", "MEMBER 4  |  SOLUTION", 12, "OLS & 3-Tier Rule")
    add_visual_frame(s12, True, CHART_DIR / "c09_scatter_ols_dark.png", 0.65, 1.56, 7.55, 5.02)
    add_neo_card(
        s12, True, 8.48, 1.56, 4.20, 1.54,
        "CORRELATION & OLS LINE", "r = +0.36  |  r_s = +0.46",
        "Intermediate link. ŷ = 1.64 + 0.0495x crosses 10 edits at 169 KB (R² = 13%, in-range only).",
        badge_color=INK,
    )
    add_neo_card(
        s12, True, 8.48, 3.30, 4.20, 1.54,
        "TIER 1: LOCK 6 OF 47 OPEN", "Stops 42.2% of Undos",
        "Lock pages with 9+ edits and 2+ undos or anon edits (captures 33% of anon edits too).",
        badge_color=ORANGE, card_override=YELLOW,
    )
    add_neo_card(
        s12, True, 8.48, 5.04, 4.20, 1.54,
        "TIERS 2 & 3: KEEP 87% OPEN", "Spares Good Contributors",
        "Watch big clean pages (Mathematical proof) and keep quiet small pages wide open.",
        badge_color=INK,
    )
    set_notes(s12, "Member 4 (Slide 2/3): Lecture 12 Pearson r (+0.360), Spearman r_s (+0.460), OLS line, and 3-tier proactive rule.")

    # SLIDE 13 (WHITE): Live Deployed Solution — WikiGuard Web App
    s13 = prs.slides.add_slide(blank)
    add_header(s13, False, "12 / LIVE WEB SOLUTION", "WikiGuard: Live Wikipedia Trust App", "MEMBER 4  |  SOLUTION", 13, "Deployed on Vercel")
    add_visual_frame(s13, False, ASSET_DIR / "wikiguard_live_app_showcase.png", 0.65, 1.56, 7.55, 5.04)
    add_neo_card(
        s13, False, 8.48, 1.56, 4.20, 1.56,
        "LIVE WIKIPEDIA FEEDS", "Zero Hardcoded Pages",
        "Auto-updates from Wikipedia's Homepage API: Trending, Featured, News and Live Edits.",
        badge_color=ORANGE,
    )
    add_neo_card(
        s13, False, 8.48, 3.30, 4.20, 1.56,
        "SEARCH ANY ARTICLE", "Instant Live Scan",
        "Search any page for live Open vs Locked status, Read/Edit links and MA301 risk score.",
        badge_color=INK,
    )
    add_neo_card(
        s13, False, 8.48, 5.04, 4.20, 1.56,
        "LIVE PRODUCTION LINK", "wikiguard-ma301.vercel.app",
        "Hosted live on Vercel with zero API keys needed so anyone can test any page free.",
        badge_color=ORANGE, card_override=YELLOW,
    )
    set_notes(s13, "Member 4 (Slide 3/3): Introduce our deployed live web app at https://wikiguard-ma301.vercel.app.")

    # =======================================================================
    # MEMBER 5 (Slides 14–16): Live Trust Walkthrough, Conclusion & Exact Sources
    # =======================================================================

    # SLIDE 14 (CAMEL): How Readers Verify Trust & Spot Manipulation Live
    s14 = prs.slides.add_slide(blank)
    add_header(s14, True, "13 / READER TRUST CHECK", "Spot Manipulation in 3 Clicks", "MEMBER 5  |  CONCLUSION", 14, "Live Pop-Up Demo")
    add_visual_frame(s14, True, ASSET_DIR / "wikiguard_popup_preview.png", 0.65, 1.56, 7.45, 5.04)
    add_neo_card(
        s14, True, 8.38, 1.56, 4.30, 1.56,
        "1. CHECK EDITABILITY & TRUST", "Instant Risk Banner",
        "Pop-up shows Open vs Locked status, Manipulation Risk alert and a 0–100% Source Trust score.",
        badge_color=ORANGE, card_override=YELLOW,
    )
    add_neo_card(
        s14, True, 8.38, 3.30, 4.30, 1.56,
        "2. SEE WHO JUST EDITED", "Registered vs Anon & Undos",
        "Shows the latest live editors, timestamps, edit notes and flags any undone or anonymous changes.",
        badge_color=ORANGE,
    )
    add_neo_card(
        s14, True, 8.38, 5.04, 4.30, 1.56,
        "3. VERIFY REAL SOURCES", "Trusted vs Social Links",
        "Checks live external citations (.edu, .gov, news vs blogs) with direct Verify links so readers confirm facts.",
        badge_color=INK,
    )
    set_notes(s14, "Member 5 (Slide 1/3): Walk through our live WikiGuard pop-up tested on Rock music.")

    # SLIDE 15 (WHITE): Final Conclusion & Honest Limitations
    s15 = prs.slides.add_slide(blank)
    add_header(s15, False, "14 / FINAL CONCLUSION", "Key Results and Honest Limits", "MEMBER 5  |  CONCLUSION", 15, "Summary & Limits")
    add_neo_card(
        s15, False, 0.65, 1.64, 5.82, 4.92,
        "WHAT WE PROVED & BUILT", "Lock Smart, Verify Sources",
        "1. Do not lock all of Wikipedia. Short and quiet open pages stay safe without locks.\n\n"
        "2. Locking just 6 risky open pages (12.8%) stops 42.2% of open undone edits while keeping 87.2% open.\n\n"
        "3. WikiGuard turns our MA301 math into a live tool where readers inspect recent editors and real cited sources before trusting any article.",
        badge_color=ORANGE,
    )
    add_neo_card(
        s15, False, 6.86, 1.64, 5.82, 4.92,
        "HONEST LIMITATIONS", "What Our Study Does Not Claim",
        "1. 30-Day Snapshot: Breaking news can spike edit counts suddenly in other months.\n\n"
        "2. Correlation ≠ Causation: Article size explains 13% of edit variance; topical events also drive edits.\n\n"
        "3. Trust Score Is a Signal: Checking domains and revert rates spots manipulation fast, but readers should still click Verify ↗ to confirm key facts.",
        badge_color=INK,
    )
    set_notes(s15, "Member 5 (Slide 2/3): Crisp conclusion and honest limitations per CCP Guidelines §4–5.")

    # SLIDE 16 (CAMEL): Exact Sources, References & Mandatory AI-Use Note
    s16 = prs.slides.add_slide(blank)
    add_header(s16, True, "15 / SOURCES & INTEGRITY", "Exact Sources and AI-Use Note", "MEMBER 5  |  CONCLUSION", 16, "Verified References")
    add_neo_card(
        s16, True, 0.65, 1.58, 6.45, 5.00,
        "EXACT SOURCES & DATA REFERENCES", "Every Fact and Dataset Cited",
        "• Walpole et al. (2016), Probability & Statistics for Engineers & Scientists (9th Ed.).\n"
        "• Dr. Muhammad Mumtaz (2026), MA301 Lectures 0–14 & CCP Guidelines, NIIT.\n"
        "• Wikimedia Foundation (2026), MediaWiki Action API (en.wikipedia.org/w/api.php) & REST Featured Feed API.\n"
        "• John Seigenthaler (Nov 29, 2005), 'A false Wikipedia biography', USA Today.\n"
        "• Marco Silva (Nov 2022), Alan MacMasters Toaster Hoax Report, BBC News.\n"
        "• Jimmy Wales (2005), Interview on Citing Encyclopedias, BusinessWeek.",
        badge_color=INK,
    )
    add_neo_card(
        s16, True, 7.38, 1.58, 5.30, 2.38,
        "LIVE PROJECT LINKS", "100% Reproducible Work",
        "• Live Web App: wikiguard-ma301.vercel.app\n"
        "• Python Pipeline: collect_wikipedia_data.py & analyze_wikipedia_ccp.py\n"
        "• Fixed Random Seed: 42 (N = 999, n = 100).",
        badge_color=ORANGE, card_override=YELLOW,
    )
    add_neo_card(
        s16, True, 7.38, 4.20, 5.30, 2.38,
        "MANDATORY AI-USE NOTE (CCP §3.3)", "Live Data & Verified Math",
        "AI helped build our Python scripts, website UI and slide layout. All article numbers came live from Wikipedia's API and our team verified every MA301 formula for viva.",
        badge_color=ORANGE,
    )
    set_notes(s16, "Member 5 (Slide 3/3): Exact citations, reproducible project links, and mandatory CCP §3.3 AI-use declaration.")

    # =======================================================================
    # SLIDE 17 — ENDING THANK YOU / ANY QUESTIONS (Exact Website Orange Footer!)
    # =======================================================================
    s17 = prs.slides.add_slide(blank)
    set_orange_grid_bg(s17)

    eb17 = s17.shapes.add_textbox(Inches(0.70), Inches(0.46), Inches(11.9), Inches(0.30))
    e17r = eb17.text_frame.paragraphs[0].add_run()
    e17r.text = "◆ WIKIGUARD  |  MA301 COMPLEX COMPUTING PROBLEM  |  FALL 2026  |  NIIT BSCS"
    e17r.font.name = TAG_FONT
    e17r.font.size = Pt(9.8)
    e17r.font.bold = True
    e17r.font.color.rgb = INK

    ctb = s17.shapes.add_textbox(Inches(0.68), Inches(0.86), Inches(5.6), Inches(1.25))
    cr_ = ctb.text_frame.paragraphs[0].add_run()
    cr_.text = "Thank you!"
    cr_.font.name = SERIF_DISPLAY
    cr_.font.bold = True
    cr_.font.italic = True
    cr_.font.size = Pt(64)
    cr_.font.color.rgb = INK

    # "Any Questions?" in Accent Yellow with Neo-Brutalist hard black offset shadow (matches .footer-giant!)
    q_sh = s17.shapes.add_textbox(Inches(6.24), Inches(1.06), Inches(6.5), Inches(1.10))
    qr_sh = q_sh.text_frame.paragraphs[0].add_run()
    qr_sh.text = "Any Questions?"
    qr_sh.font.name = SERIF_DISPLAY
    qr_sh.font.bold = True
    qr_sh.font.italic = True
    qr_sh.font.size = Pt(52)
    qr_sh.font.color.rgb = INK

    q_fg = s17.shapes.add_textbox(Inches(6.18), Inches(1.00), Inches(6.5), Inches(1.10))
    qr = q_fg.text_frame.paragraphs[0].add_run()
    qr.text = "Any Questions?"
    qr.font.name = SERIF_DISPLAY
    qr.font.bold = True
    qr.font.italic = True
    qr.font.size = Pt(52)
    qr.font.color.rgb = YELLOW

    csub = s17.shapes.add_textbox(Inches(0.72), Inches(2.22), Inches(10.5), Inches(0.45))
    csr = csub.text_frame.paragraphs[0].add_run()
    csr.text = "Lock smart with statistics. Verify editors and sources live with WikiGuard."
    csr.font.name = BODY_FONT
    csr.font.bold = True
    csr.font.size = Pt(14.5)
    csr.font.color.rgb = INK

    add_neo_pill(s17, 0.72, 2.82, 3.30, 0.44, "wikiguard-ma301.vercel.app", YELLOW, INK, 10.2, bold=True)
    add_neo_pill(s17, 4.24, 2.82, 2.55, 0.44, "7 MA301 Methods", WHITE, INK, 10.2, bold=True)
    add_neo_pill(s17, 7.00, 2.82, 2.85, 0.44, "42% Undos Stopped", INK, YELLOW, 10.2, bold=True, shadow=0.04)

    add_neo_card(
        s17, True, 5.95, 3.82, 6.72, 2.38,
        "READY FOR LIVE DEMO & VIVA", "Try Any Wikipedia Article Live Right Now",
        "Ask us to scan any Wikipedia topic live on wikiguard-ma301.vercel.app to inspect its lock status, recent editors, source reliability score and MA301 statistical prediction!",
        badge_color=ORANGE, card_override=WHITE,
    )

    add_bottom_left_cloud(
        s17,
        lead_name="Noman Arshad (F2025-CS-006)",
        team_line="Member 2  |  Member 3  |  Member 4  |  Member 5",
    )

    set_notes(
        s17,
        "Closing Slide (not counted in the 15 member slides): Thank Dr. Mumtaz and invite the class to test any Wikipedia topic live on "
        "https://wikiguard-ma301.vercel.app!",
    )

    prs.save(str(PPTX_PATH))
    print(f"Saved website-themed 17-slide 5-member presentation: {PPTX_PATH}")


def main() -> None:
    res = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    build_deck(res)


if __name__ == "__main__":
    main()

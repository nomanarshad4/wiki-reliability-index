"""
MA301 — Probability and Statistics (Complex Computing Problem)
Builds the formatted 6-page Academic CCP Report (DOCX + PDF via Word COM)
strictly following CCP_Guidelines_MA301.pdf (4–6 pages, all 6 required sections).

Usage:
    python src/build_report.py
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = PROJECT_ROOT / "outputs" / "analysis_results.json"
FIG_DIR = PROJECT_ROOT / "figures"
REPORT_DIR = PROJECT_ROOT / "report"
DOCX_PATH = REPORT_DIR / "MA301_CCP_Wikipedia_Edit_Storms_Report.docx"
PDF_PATH = REPORT_DIR / "MA301_CCP_Wikipedia_Edit_Storms_Report.pdf"

# Colors
HEX_NAVY = "1B365D"
HEX_TEAL = "2A7B88"
HEX_LIGHT_BLUE = "EEF4F8"
HEX_ALT_ROW = "F8FAFC"
HEX_BORDER = "CBD5E1"
HEX_CALLOUT_BG = "F1F5F9"
HEX_AMBER_BG = "FFFBEB"
HEX_AMBER_BORDER = "D97706"

RGB_NAVY = RGBColor(0x1B, 0x36, 0x5D)
RGB_TEAL = RGBColor(0x2A, 0x7B, 0x88)
RGB_DARK = RGBColor(0x1E, 0x29, 0x3B)
RGB_MUTED = RGBColor(0x47, 0x55, 0x69)
RGB_CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)


def set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=35, bottom=35, left=75, right=75) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, border_color=HEX_BORDER) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{HEX_NAVY}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{HEX_NAVY}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_bottom_border(paragraph, color=HEX_NAVY, sz="10") -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="2" w:color="{color}"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)


def add_callout(doc: Document, title: str, body: str, bg=HEX_CALLOUT_BG, border=HEX_NAVY) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Inches(7.1)
    set_cell_shading(cell, bg)
    set_cell_margins(cell, top=55, bottom=55, left=110, right=100)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="20" w:space="0" w:color="{border}"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r_t = p.add_run(title + " ")
    r_t.bold = True
    r_t.font.name = "Calibri"
    r_t.font.size = Pt(8.8)
    r_t.font.color.rgb = RGB_NAVY
    r_b = p.add_run(body)
    r_b.font.name = "Calibri"
    r_b.font.size = Pt(8.6)
    r_b.font.color.rgb = RGB_DARK


def add_section_heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5.0)
    p.paragraph_format.space_after = Pt(2.0)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGB_NAVY
    add_bottom_border(p, color=HEX_NAVY, sz="8")


def add_sub_heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3.0)
    p.paragraph_format.space_after = Pt(1.2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(9.2)
    r.font.color.rgb = RGB_TEAL


def add_body(doc: Document, text: str, bold_prefix: str = "", space_after: float = 2.0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.04
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Calibri"
        rb.font.size = Pt(8.5)
        rb.font.color.rgb = RGB_NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGB_DARK


def add_bullet(doc: Document, bold_lead: str, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.16)
    p.paragraph_format.first_line_indent = Inches(-0.11)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1.2)
    p.paragraph_format.line_spacing = 1.03
    rb = p.add_run("• " + bold_lead)
    rb.bold = True
    rb.font.name = "Calibri"
    rb.font.size = Pt(8.3)
    rb.font.color.rgb = RGB_NAVY
    rt = p.add_run(text)
    rt.font.name = "Calibri"
    rt.font.size = Pt(8.3)
    rt.font.color.rgb = RGB_DARK


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    aligns: list[int] | None = None,
    font_size: float = 7.5,
) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    # Prevent row split across pages
    for tr in tbl._tbl.tr_lst:
        trPr = tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))

    # Header row
    hdr_row = tbl.rows[0]
    hdr_row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Inches(col_widths[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, HEX_NAVY)
        set_cell_margins(cell, top=24, bottom=24, left=50, right=50)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.alignment = aligns[j] if aligns else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows (keep short tables together so none break awkwardly across pages)
    keep_together = len(rows) <= 10
    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        bg = HEX_ALT_ROW if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            cell.width = Inches(col_widths[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=20, bottom=20, left=50, right=50)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.01
            if keep_together and i < len(rows) - 1:
                p.paragraph_format.keep_with_next = True
            p.alignment = aligns[j] if aligns else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            if j == 0:
                r.bold = True
                r.font.color.rgb = RGB_NAVY
            else:
                r.font.color.rgb = RGB_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(1.5)


def add_figure(doc: Document, filename: str, caption: str, width_in: float = 5.6) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(1.5)
    p_img.paragraph_format.space_after = Pt(0.5)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(FIG_DIR / filename), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(2.5)
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.name = "Calibri"
    rc.font.size = Pt(7.6)
    rc.font.color.rgb = RGB_MUTED


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("MA301 — Probability & Statistics CCP Report  |  When Should Wikipedia Lock an Article?   |   Page ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(8)
    r1.font.color.rgb = RGB_MUTED
    fld = parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="PAGE"/>')
    p._p.append(fld)


def build_docx(res: dict) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()

    # Compact academic margins (0.58 in top/bottom, 0.65 in left/right -> 7.2 in usable width)
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(0.46)
    sec.bottom_margin = Inches(0.46)
    sec.left_margin = Inches(0.60)
    sec.right_margin = Inches(0.60)
    add_page_number_footer(sec)

    # -----------------------------------------------------------------------
    # TITLE BANNER (Executive Academic Header — No Wasted Cover Page)
    # -----------------------------------------------------------------------
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    banner.autofit = False
    bcell = banner.cell(0, 0)
    bcell.width = Inches(7.2)
    set_cell_shading(bcell, HEX_NAVY)
    set_cell_margins(bcell, top=85, bottom=85, left=130, right=130)

    p1 = bcell.paragraphs[0]
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(2)
    r_sub = p1.add_run("MA301 — PROBABILITY AND STATISTICS  |  COMPLEX COMPUTING PROBLEM (CCP) REPORT")
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(8.5)
    r_sub.bold = True
    r_sub.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    p2 = bcell.add_paragraph()
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(3)
    r_title = p2.add_run("When Should Wikipedia Lock an Article? A Statistical Study of Article Size and Edit Storms")
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(14.0)
    r_title.bold = True
    r_title.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    p3 = bcell.add_paragraph()
    p3.paragraph_format.space_before = Pt(0)
    p3.paragraph_format.space_after = Pt(0)
    r_meta = p3.add_run(
        "Student: Noman Arshad (F2025-CS-006)  •  Section: F25-CS-A (BSCS, NIIT)  •  "
        "Instructor: Dr. Muhammad Mumtaz  •  Date: 26 Dec 2026  •  Tools: Python 3.14 (MediaWiki API, NumPy, SciPy, Matplotlib)"
    )
    r_meta.font.name = "Calibri"
    r_meta.font.size = Pt(8.0)
    r_meta.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    sp0 = doc.add_paragraph()
    sp0.paragraph_format.space_after = Pt(2)

    # Extract key metrics
    ds = res["descriptive"]["article_size_kb"]
    de = res["descriptive"]["edits_30d"]
    du = res["descriptive"]["unique_editors_30d"]
    dr = res["descriptive"]["reverted_edits_30d"]
    fs = res["frequency_tables"]["article_size_kb"]
    fe = res["frequency_tables"]["edits_30d"]
    ct_ls = res["conditional_probability"]["size_vs_storm"]
    ct_or = res["conditional_probability"]["open_vs_revert"]
    ct_os = res["conditional_probability"]["open_vs_storm"]
    pm = res["poisson_model"]
    sc = res["sampling_and_ci"]
    ht = res["hypothesis_test_9step"]
    cr = res["correlation_and_regression"]["primary_size_vs_edits"]
    cr2 = res["correlation_and_regression"]["secondary_pairs"]
    pol = res["policy_evaluation"]

    # -----------------------------------------------------------------------
    # SECTION 1: PROBLEM STATEMENT, DECISION QUESTION & COMPLEXITY JUSTIFICATION
    # -----------------------------------------------------------------------
    add_section_heading(doc, "1. Problem Statement, Decision Question & NCEAC Complexity Justification")
    add_body(
        doc,
        "English Wikipedia is an open encyclopedia that anyone can edit. While most articles receive only a handful of quiet updates per month, high-visibility pages periodically experience intense edit storms—sudden bursts of revisions, often accompanied by anonymous vandalism and repeated undos (reverts). Moderators manage this risk using semi-protection (autoconfirmed lock), which blocks unregistered and brand-new accounts while keeping pages editable by established volunteers. Currently, protection is applied mostly reactively after disruption begins. Locking too aggressively shuts out genuine newcomers; locking too late exposes millions of readers to vandalism.",
    )
    add_callout(
        doc,
        "Core Decision Question:",
        "Should Wikipedia moderators proactively semi-protect large, high-velocity Vital Articles before vandalism escalates—and what measurable, data-backed threshold rule best isolates true edit storms from routine maintenance without locking out constructive volunteers?",
        bg=HEX_LIGHT_BLUE,
        border=HEX_NAVY,
    )
    sp1 = doc.add_paragraph()
    sp1.paragraph_format.space_after = Pt(1.5)

    add_body(
        doc,
        "1) How skewed and dispersed are article sizes and 30-day edit volumes across core articles?  "
        "2) Are edit storms statistically dependent on article size and protection status?  "
        "3) Do monthly edits follow a uniform random Poisson process or arrive in bursty clusters, and does the true population mean exceed a sustainable manual-review limit of 5 edits/month?  "
        "4) How strongly does article size predict expected monthly edits, and which currently open articles require immediate proactive semi-protection?",
        bold_prefix="Specific Sub-Questions: ",
    )

    add_styled_table(
        doc,
        ["NCEAC Complexity Attribute", "How This Study Demonstrates the Attribute"],
        [
            [
                "Depth of Knowledge (Mandatory)",
                "Integrates seven MA301 course frameworks (Lectures 1–14): Sturges' grouping & AM/GM/HM, conditional probability & Bayes' Theorem, Poisson modeling, Normal Empirical Rule, CLT with Finite Population Correction (FPC), 95% Z-CI, 9-step critical-region Z-test, and Pearson/Spearman correlation + OLS regression—verifying assumptions at every stage.",
            ],
            [
                "Depth of Analysis (Mandatory)",
                "Actively tests and rejects ill-fitting models: proves homogeneous Poisson fails (variance/mean = 14.68×) and raw Normal fails (predicts 23.7% negative edits), reconciles reactive selection bias on already-protected pages, and checks outlier sensitivity (Ali = 85 edits; Mathematical proof = 32 single-editor benign edits).",
            ],
            [
                "Requirement Identification",
                "Translates vague terms ('busy page', 'edit storm', 'safe workload') into explicit operational definitions: Edit Storm = ≥10 edits/30d (top quartile, Q3 = 9), Safe Manual Limit μ0 = 5.0 edits/30d, and multi-signal revert/anonymous triggers.",
            ],
            [
                "Stakeholders & Conflicting Goals",
                "Balances three competing groups: readers (want accurate, unvandalized content), newcomers (want open editing access), and volunteer administrators (have finite patrol time).",
            ],
            [
                "Consequences of Wrong Decisions",
                "False positives (over-locking, e.g., locking benign single-editor cleanups) erode Wikipedia's open-collaboration mission; false negatives (under-locking) leave high-traffic articles vulnerable to sustained vandalism and revert wars.",
            ],
        ],
        col_widths=[1.85, 5.35],
        font_size=7.6,
    )

    # -----------------------------------------------------------------------
    # SECTION 2: DATA COLLECTION & DESCRIPTIVE ANALYSIS
    # -----------------------------------------------------------------------
    add_section_heading(doc, "2. Data Collection & Descriptive Analysis (Lectures 1–3)")
    add_body(
        doc,
        "Live data was collected reproducibly using Python (src/collect_wikipedia_data.py) via Wikipedia's official public MediaWiki Action API (https://en.wikipedia.org/w/api.php). To avoid cherry-picking, our population frame is English Wikipedia's officially curated Level-3 Vital Articles (Wikipedia:Vital articles/Level/3, N = 999 core encyclopedia articles). We drew a simple random sample without replacement of n = 100 distinct mainspace articles using a fixed seed (random.seed(42); sampling fraction n/N = 10.01% > 5%, qualifying for FPC). For every article, we recorded byte size (converted to KB), exact 30-day revision counts (UTC window 2026-11-26 12:00Z to 2026-12-26 12:00Z), unique editors, unregistered (IP/temporary account) edits, MediaWiki-tagged reverted edits (mw-reverted), and edit-protection status (53 protected, 47 open). Ethics: All records are public encyclopedia metadata; no private user data was collected or altered.",
    )

    add_styled_table(
        doc,
        ["Metric (Lectures 1–3)", "Article Size (KB)", "Edits (30 Days)", "Unique Editors", "Reverted Edits"],
        [
            ["Sample Size (n) / Positive (n+)", f"100 / {ds['n_positive']}", f"100 / {de['n_positive']} (9 zeros)", f"100 / {du['n_positive']} (9 zeros)", f"100 / {dr['n_positive']} (62 zeros)"],
            ["Arithmetic Mean (AM, x̄)", f"{ds['mean_AM']:.2f} KB", f"{de['mean_AM']:.2f} (AM+ = {de['mean_AM_positive_only']:.2f})", f"{du['mean_AM']:.2f} (AM+ = {du['mean_AM_positive_only']:.2f})", f"{dr['mean_AM']:.2f} (AM+ = {dr['mean_AM_positive_only']:.2f})"],
            ["Geometric Mean (GM) / Harmonic (HM)*", f"{ds['geometric_mean_GM']:.2f} / {ds['harmonic_mean_HM']:.2f} KB", f"{de['geometric_mean_GM']:.2f} / {de['harmonic_mean_HM']:.2f}", f"{du['geometric_mean_GM']:.2f} / {du['harmonic_mean_HM']:.2f}", f"{dr['geometric_mean_GM']:.2f} / {dr['harmonic_mean_HM']:.2f}"],
            ["AM ≥ GM ≥ HM Inequality Verified?", "Yes (119.07 ≥ 96.20 ≥ 75.97)", "Yes (8.27 ≥ 5.22 ≥ 3.42)", "Yes (4.64 ≥ 3.68 ≥ 2.82)", "Yes (2.34 ≥ 1.73 ≥ 1.44)"],
            ["Median (Q2) / Mode", f"{ds['median']:.2f} KB / {fs['grouped_mode']:.1f} (grp)", f"{de['median']:.1f} / {de['ungrouped_mode'][0]:.0f} (f=11)", f"{du['median']:.1f} / {du['ungrouped_mode'][0]:.0f} (f=14)", f"{dr['median']:.1f} / {dr['ungrouped_mode'][0]:.0f} (f=62)"],
            ["Q1 / Q3 / Quartile Dev. (QD)", f"{ds['Q1']:.1f} / {ds['Q3']:.1f} / {ds['QD']:.1f}", f"{de['Q1']:.1f} / {de['Q3']:.1f} / {de['QD']:.1f}", f"{du['Q1']:.1f} / {du['Q3']:.1f} / {du['QD']:.1f}", f"{dr['Q1']:.1f} / {dr['Q3']:.1f} / {dr['QD']:.1f}"],
            ["Min – Max (Range R)", f"{ds['min']:.1f} – {ds['max']:.1f} ({ds['range']:.1f})", f"0 – 85 (85)", f"0 – 18 (18)", f"0 – 16 (16)"],
            ["Mean Dev. (MD) / Std. Dev. (s)", f"{ds['MD']:.2f} / {ds['std_dev_s']:.2f} KB", f"{de['MD']:.2f} / {de['std_dev_s']:.2f}", f"{du['MD']:.2f} / {du['std_dev_s']:.2f}", f"{dr['MD']:.2f} / {dr['std_dev_s']:.2f}"],
            ["Variance (s²) / Coeff. of Var. (CV)", f"{ds['variance_s2']:.1f} / {ds['CV_pct']:.2f}%", f"{de['variance_s2']:.2f} / {de['CV_pct']:.2f}%", f"{du['variance_s2']:.2f} / {du['CV_pct']:.2f}%", f"{dr['variance_s2']:.2f} / {dr['CV_pct']:.2f}%"],
            ["Distribution Shape (Skewness)", "Right-Skewed (Mean > Med)", "Strongly Right-Skewed", "Right-Skewed", "Extreme Right-Skewed"],
        ],
        col_widths=[2.15, 1.32, 1.35, 1.2, 1.18],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=7.4,
    )
    add_body(
        doc,
        "*Per Lecture 2, GM and HM are strictly defined on positive observations (x > 0), so for count variables with zeros they are computed on the active subset (n+ = 91 for edits/editors; n+ = 38 for reverts), where AM ≥ GM ≥ HM holds exactly in all four cases. Applying Sturges' Rule (k = 1 + 3.322 log10(100) = 7.64 ≈ 8 classes), grouped frequency tables yield class width h = 45 KB for size (grouped x̄ = 115.8 KB, grouped median = 97.2 KB, grouped mode = 50.8 KB) and h = 11 edits for 30-day edits (83% of articles fall in 0–<11 edits, while a long right tail stretches to Ali at 85 edits and Pakistan at 36 edits with 16 reverts). Relative dispersion is over twice as large for edits (CV = 139.63%) as for article size (CV = 64.20%), confirming extreme inequality in editorial attention.",
        space_after=2.0,
    )
    add_figure(
        doc,
        "fig1_descriptive_distributions.png",
        "Figure 1: Sturges' Rule (k = 8) histograms and Less-Than / More-Than cumulative frequency ogives for Article Size (KB) and 30-Day Edits (n = 100 live English Wikipedia Level-3 Vital Articles).",
        width_in=5.55,
    )

    # -----------------------------------------------------------------------
    # SECTION 3: PROBABILITY MODELS (CONDITIONAL PROBABILITY + POISSON)
    # -----------------------------------------------------------------------
    add_section_heading(doc, "3. Probability Models: Dependence Analysis & Discrete Poisson Fit (Lectures 5, 6, 8)")
    add_sub_heading(doc, "3.1 Conditional Probability, Formal Independence Check & Bayes' Theorem (Lectures 5–6)")
    add_body(
        doc,
        "We operationalize an Edit Storm as S = {edits_30d ≥ 10} (the top quartile, since Q3 = 9; 24/100 articles) and split articles at the sample median size (99.33 KB) into Large (L, n = 50) vs. Short (L', n = 50). We also evaluate whether an article is Open/Unprotected (O, n = 47) vs. Already Protected (O', n = 53) against Revert Incidence R = {reverted_edits_30d ≥ 1} (38/100 articles).",
    )

    # Compact combined contingency tables
    t_ls = ct_ls["table"]
    t_or = ct_or["table"]
    add_styled_table(
        doc,
        ["Contingency Table (n = 100)", "Event B = Yes", "Event B = No", "Row Total", "Conditional P(B | Row)", "Formal Independence & Bayes Check"],
        [
            [
                "Table A: Large (≥ 99.3 KB) vs. Edit Storm",
                f"{t_ls['A_and_B']} (Storm)",
                f"{t_ls['A_and_notB']} (Quiet)",
                "50",
                f"P(S | L) = {ct_ls['P_B_given_A']:.3f} (34.0%)",
                f"P(L∩S) = 0.170 ≠ P(L)P(S) = 0.120 ⇒ NOT Independent",
            ],
            [
                "Table A: Short (< 99.3 KB) vs. Edit Storm",
                f"{t_ls['notA_and_B']} (Storm)",
                f"{t_ls['notA_and_notB']} (Quiet)",
                "50",
                f"P(S | L') = {ct_ls['P_B_given_notA']:.3f} (14.0%)",
                f"Relative Risk = 2.43×  |  Bayes: P(L | S) = 17/24 = 70.8%",
            ],
            [
                "Table B: Open (Unprotected) vs. Revert ≥ 1",
                f"{t_or['A_and_B']} (Reverted)",
                f"{t_or['A_and_notB']} (Clean)",
                "47",
                f"P(R | O) = {ct_or['P_B_given_A']:.3f} (48.9%)",
                f"P(O∩R) = 0.230 ≠ P(O)P(R) = 0.179 ⇒ NOT Independent",
            ],
            [
                "Table B: Protected vs. Revert ≥ 1",
                f"{t_or['notA_and_B']} (Reverted)",
                f"{t_or['notA_and_notB']} (Clean)",
                "53",
                f"P(R | O') = {ct_or['P_B_given_notA']:.3f} (28.3%)",
                f"Semi-protection cuts revert risk by 42.1% & anon edits to 0%",
            ],
        ],
        col_widths=[1.85, 0.78, 0.78, 0.56, 1.25, 1.98],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=7.3,
    )
    add_body(
        doc,
        "Key Probabilistic Insights: First, large articles face 2.43× the edit-storm probability of shorter articles (34.0% vs. 14.0%), and by Bayes' Theorem, P(Large | Storm) = [P(L)P(S|L)] / [P(L)P(S|L) + P(L')P(S|L')] = (0.50×0.34)/0.24 = 70.83%—over 7 in 10 storms strike above-median articles. Second, open articles are 1.73× more likely to suffer a reverted edit than protected articles (48.9% vs. 28.3%) and absorb 100% of all 33 unregistered edits (44.7% of open articles vs. 0.0% of protected articles). Notably, protected pages still exhibit a higher raw storm rate (32.1% vs. 14.9% on open pages) and larger mean size (150.8 KB vs. 83.3 KB) due to reactive selection bias: administrators already locked many historically contentious pages, yet 7 open articles still experienced storms (≥10 edits) during this window.",
    )
    add_figure(
        doc,
        "fig2_contingency_conditional_prob.png",
        "Figure 2: (A) Conditional probability of edit storms by article size versus the 24.0% independence baseline; (B) Revert and unregistered-edit incident rates on Open vs. Protected articles.",
        width_in=5.5,
    )

    add_sub_heading(doc, "3.2 Discrete Probability Model: Poisson Fit & Proof of Edit Clustering (Lecture 8)")
    add_body(
        doc,
        "Because 30-day edits count discrete events inside a fixed time interval, a textbook starting model is X ~ Poisson(λ), where λ = x̄ = 7.53 edits/30 days. A defining mathematical property of the Poisson distribution (Lecture 8) is equi-dispersion: E(X) = Var(X) = λ. Testing this assumption against our data reveals a dramatic breakdown: while the Poisson model predicts σ² = 7.53 (σ = 2.74), the observed sample variance is s² = 110.55 (s = 10.51)—a variance-to-mean dispersion ratio of 14.68×!",
    )

    p_rows = [
        [
            b["bucket"] + " edits",
            str(b["observed_count"]),
            f"{b['poisson_prob']:.5f}",
            f"{b['expected_count']:.2f}",
            f"{b['diff_obs_minus_exp']:+.2f}",
        ]
        for b in pm["buckets"]
    ]
    add_styled_table(
        doc,
        ["30-Day Edit Bucket", "Observed Count (O)", "Poisson(7.53) Prob.", "Expected Count (E = 100·P)", "Discrepancy (O − E)"],
        p_rows,
        col_widths=[1.45, 1.3, 1.45, 1.6, 1.4],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER] * 5,
        font_size=7.6,
    )
    add_body(
        doc,
        "Model Fit Verdict (Depth of Analysis): The Poisson(7.53) model severely underpredicts both quiet pages (P(X=0) = 0.00054 predicts 0.05 zero-edit articles vs. 9 observed; 5.8 expected in 1–3 edits vs. 30 observed) and severe edit storms (P(X ≥ 20) = 0.00012 predicts 0.01 extreme articles vs. 7 observed, reaching 85 edits). Rejecting the naive Poisson assumption mathematically proves that Wikipedia edits do NOT arrive independently at a uniform constant rate—instead, real-world events, controversies, and revert loops generate heavy temporal clustering (edit storms). Consequently, moderation policy cannot rely on homogeneous Poisson tail probabilities to set thresholds.",
    )
    add_figure(
        doc,
        "fig3_poisson_vs_observed.png",
        "Figure 3: Observed 30-day edit counts vs. theoretical Poisson(λ = 7.53) expected frequencies across seven buckets, demonstrating 14.68× overdispersion.",
        width_in=5.15,
    )

    # -----------------------------------------------------------------------
    # SECTION 4: INFERENCE & RELATIONSHIPS BETWEEN VARIABLES
    # -----------------------------------------------------------------------
    add_section_heading(doc, "4. Inferential Analysis & Variable Relationships (Lectures 10–14)")
    add_sub_heading(doc, "4.1 Normal Distribution Check, CLT, Finite Population Correction & Z Confidence Intervals")
    add_body(
        doc,
        "Normal Fit Check (Lecture 10): Applying the Empirical Rule (68.26% / 95.44% / 99.72% within ±1s, ±2s, ±3s) shows that Article Size is moderately right-skewed (72.0% / 98.0% / 99.0% within ±1s/2s/3s; inverse Normal P90 = 119.07 + 1.2816(76.44) = 217.0 KB vs. actual P90 = 235.0 KB). In sharp contrast, raw single-article 30-day edits fail Normality completely: 92.0% fall within ±1s because x̄ − 1s = 7.53 − 10.51 = −2.98 edits (physically impossible negative edits!), and a naive Normal model assigns P(X < 0) = P(Z < −0.716) = 23.69% and overestimates P(X ≥ 10) at 40.71% vs. the true 24.0%.",
    )
    add_body(
        doc,
        "Sampling Distribution via CLT & FPC (Lectures 11 & 13): Although individual edit counts are non-Normal, because n = 100 ≥ 30, the Central Limit Theorem guarantees that the sampling distribution of the sample mean x̄ is approximately Normal with standard error SE = s / √n = 10.5145 / √100 = 1.0514 edits (a 10× reduction in variability relative to single articles). Furthermore, since we sampled without replacement from a finite population of N = 999 Level-3 Vital Articles (n/N = 10.01% > 5%), Lecture 11's Finite Population Correction (FPC = √[(999−100)/(999−1)] = 0.9491) tightens the standard error to SE_FPC = 0.9979 edits.",
    )

    add_styled_table(
        doc,
        ["Confidence Level (z_α/2)", "Standard Z-CI (x̄ ± z·SE)", "Margin (±)", "FPC-Adjusted Z-CI (N=999)", "Operational Interpretation"],
        [
            ["90% (z = 1.645)", f"[{sc['ci_edits_standard']['90%']['lower']:.2f}, {sc['ci_edits_standard']['90%']['upper']:.2f}]", f"±{sc['ci_edits_standard']['90%']['margin_of_error']:.2f}", f"[{sc['ci_edits_fpc']['90%']['lower']:.2f}, {sc['ci_edits_fpc']['90%']['upper']:.2f}]", "Narrowest; 10% error risk"],
            ["95% (z = 1.960) — Primary", f"[{sc['ci_edits_standard']['95%']['lower']:.2f}, {sc['ci_edits_standard']['95%']['upper']:.2f}]", f"±{sc['ci_edits_standard']['95%']['margin_of_error']:.2f}", f"[{sc['ci_edits_fpc']['95%']['lower']:.2f}, {sc['ci_edits_fpc']['95%']['upper']:.2f}]", "Entire interval lies strictly above μ0 = 5.0"],
            ["99% (z = 2.575)", f"[{sc['ci_edits_standard']['99%']['lower']:.2f}, {sc['ci_edits_standard']['99%']['upper']:.2f}]", f"±{sc['ci_edits_standard']['99%']['margin_of_error']:.2f}", f"[{sc['ci_edits_fpc']['99%']['lower']:.2f}, {sc['ci_edits_fpc']['99%']['upper']:.2f}]", "Widest; high-certainty upper planning bound"],
            ["95% Z-CI — Article Size", f"[{sc['ci_size_95']['standard'][0]:.2f}, {sc['ci_size_95']['standard'][1]:.2f}] KB", "±14.98 KB", f"[{sc['ci_size_95']['fpc_adjusted'][0]:.2f}, {sc['ci_size_95']['fpc_adjusted'][1]:.2f}] KB", "True mean size of Vital-3 articles"],
        ],
        col_widths=[1.45, 1.38, 0.72, 1.45, 2.2],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=7.4,
    )

    add_sub_heading(doc, "4.2 One-Sample Hypothesis Test — 9-Step Critical-Region Procedure (Lecture 14)")
    add_body(
        doc,
        "Suppose volunteer patrollers can reliably inspect at most μ0 = 5.0 edits per vital article per 30 days (matching the sample median of quiet routine upkeep). We formally test whether the true mean monthly edit rate exceeds this safe manual-moderation threshold using Dr. Mumtaz's 9-step critical-region method (Case I: σ unknown, n = 100 > 30):",
    )
    add_styled_table(
        doc,
        ["Step", "Procedure Component", "Execution on Wikipedia Level-3 Vital Articles Dataset (n = 100)"],
        [
            ["1", "Hypotheses", "H0: μ ≤ 5.0 edits/30d (within safe manual review limit)   vs.   H1: μ > 5.0 edits/30d (exceeds safe limit)"],
            ["2 & 3", "Test Type & Alpha", "Right-tailed (one-tailed) Z-test at significance level α = 0.05 (sensitivity check at α = 0.01)"],
            ["4", "Test Statistic", "Z = (x̄ − μ0) / (s / √n) = (7.53 − 5.00) / (10.5145 / √100) = +2.406   [With FPC: Z_FPC = +2.535]"],
            ["5 & 6", "Critical Value & Curve", "At α = 0.05 (1-tailed), z_crit = +1.645 ⇒ Rejection Region: Z > +1.645 (illustrated in Figure 4B)"],
            ["7 & 8", "Comparison & Decision", "Since Z_calc = +2.406 > +1.645 (and > +2.326 at α = 0.01), it falls deep in the rejection region ⇒ REJECT H0"],
            ["9", "Plain-English Conclusion", "Strong statistical evidence that mean 30-day edits across Vital-3 articles exceed the safe 5-edit manual limit. Subgroup Z-tests clarify why: Large articles (n=50, x̄=10.48, Z=+2.94) strongly reject H0, whereas Short articles (n=50, x̄=4.58, Z=−0.53) and Open articles (n=47, x̄=5.51, Z=+0.65) do NOT reject H0—proving blanket locking is unnecessary!"],
        ],
        col_widths=[0.5, 1.35, 5.35],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=7.4,
    )
    add_figure(
        doc,
        "fig4_normal_clt_hypothesis_test.png",
        "Figure 4: (A) CLT sampling distribution of x̄ with 95% Z-CI and FPC overlay; (B) Lecture 14 Step-6 Standard Normal critical-region diagram showing Z_calc = +2.406 inside the α = 0.05 rejection region.",
        width_in=5.6,
    )

    add_sub_heading(doc, "4.3 Correlation & Simple Linear Regression (Lecture 12)")
    add_body(
        doc,
        "Using Lecture 12 closed-form sums (Σx = 11,906.85 KB, Σy = 753 edits, Σxy = 118,290.07, Σx² = 1,996,204.2), we evaluate whether Article Size (X, in KB) predicts 30-Day Edits (Y). Under Dr. Mumtaz's correlation strength scale (|r| < 0.25 weak, 0.25 ≤ |r| ≤ 0.75 intermediate, |r| > 0.75 strong): Pearson r = +0.3598 (Intermediate positive linear relationship) and Spearman rank correlation rs = +0.4601 (Intermediate positive monotonic relationship). Spearman rs is notably stronger than Pearson r because ranks are resistant to extreme single-article bursts like Ali (85 edits at 161.1 KB; removing Ali alone raises Pearson r to +0.4776). Secondary checks confirm Size correlates intermediately with Unique Editors (r = +0.495, rs = +0.498), while Edits vs. Unique Editors shows a Strong monotonic link (rs = +0.862, |r| > 0.75).",
    )
    add_body(
        doc,
        f"Fitted OLS Simple Linear Regression Line: ŷ = {cr['ols_intercept_a']:.3f} + {cr['ols_slope_b']:.5f}·x, with R² = {cr['r_squared_pct']:.2f}% and standard error of estimate s_e = {cr['std_error_of_estimate_se']:.2f} edits. Each +100 KB of article length predicts +{cr['edits_per_100kb']:.2f} additional edits/30 days. Strictly within our observed size range [17.4, 362.1 KB] (never extrapolating outside observed X), predicted monthly edits are: 4.11 (at 50 KB), 6.59 (at 100 KB), 9.06 (at 150 KB), 10.05 (at 170 KB—crossing our 10-edit storm threshold at 169.0 KB!), 14.01 (at 250 KB), and 18.96 (at 350 KB). Residual Analysis & Causation Warning: Because R² = 12.95%, article size alone explains only ~13% of edit variance; residuals (Figure 5B) widen at larger sizes and reveal major positive outliers such as Ali (+75.4), Mathematical proof (+28.0), and Pakistan (+16.4). Correlation does NOT prove that length causes edits—rather, historically significant topics grow longer AND attract higher traffic. Thus, article size is an effective early-warning screening feature, not a standalone lock trigger.",
    )
    add_figure(
        doc,
        "fig5_correlation_regression.png",
        "Figure 5: (A) Scatter plot of Article Size vs. 30-Day Edits by protection status with fitted OLS line (ŷ = 1.64 + 0.0495x) and storm-threshold crossover (~169 KB); (B) Residual diagnostic plot identifying high-leverage outliers.",
        width_in=5.6,
    )

    # -----------------------------------------------------------------------
    # SECTION 5: CONCLUSION, DECISION RULE, ASSUMPTIONS & LIMITATIONS
    # -----------------------------------------------------------------------
    add_section_heading(doc, "5. Operational Recommendation, Assumptions & Limitations")
    add_body(
        doc,
        "Synthesizing all seven statistical analyses answers our decision question clearly: Wikipedia should NOT blanket-lock all Vital Articles (since short and open articles remain within safe manual review capacity, Z = −0.53 and +0.65), nor should it wait passively for full vandalism meltdowns (since edits arrive in 14.68× overdispersed bursts and open pages face 48.9% revert incidence vs. 28.3% on protected pages). Instead, we recommend a 3-Tier Proactive Semi-Protection Triage Policy for unprotected articles:",
    )
    add_bullet(
        doc,
        "Tier 1 — Proactive Semi-Protect Now (6 / 47 open articles = 12.8%): ",
        "Apply temporary autoconfirmed semi-protection when an open article reaches ≥9 edits/30d with ≥2 reverted or unregistered edits (or Size ≥170 KB & ≥10 edits with ≥1 revert/anon edit). Across our 47 live open articles, locking just 6 pages—Rock music (202.8 KB, 16 edits, 4 rev), Knife (41.4 KB, 10 edits, 4 rev), Pop music (49.2 KB, 10 edits, 4 rev), Arthropod (144.3 KB, 9 edits, 4 rev), Imperialism (143.3 KB, 9 edits, 2 rev), and Abiogenesis (190.0 KB, 10 edits, 1 rev)—captures 42.2% (19/45) of ALL reverted edits and 33.3% (11/33) of ALL unregistered edits while keeping 87.2% of open pages completely unlocked!",
    )
    add_bullet(
        doc,
        "Tier 2 — Automated Watchlist / Early Warning (13 / 47 open articles = 27.7%): ",
        "Monitor open articles with Size ≥100 KB (median risk split: 2.43× storm rate) OR ≥10 edits/30d without revert/anon spikes. Crucially, this multi-signal filter avoids falsely locking constructive bursts such as Mathematical proof (32 edits by 1 single editor, 0 reverts) and Paleontology (14 edits, 0 reverts).",
    )
    add_bullet(
        doc,
        "Tier 3 — Keep Fully Open (28 / 47 open articles = 59.6%): ",
        "Short (<100 KB), low-velocity (<10 edits/30d), low-revert pages stay fully open to welcome newcomer volunteers.",
    )
    add_figure(
        doc,
        "fig6_protection_decision_matrix.png",
        "Figure 6: Operational semi-protection triage map for the 47 currently unprotected Level-3 Vital Articles (bubble area scaled by 30-day reverted edits), isolating 6 high-priority Tier-1 lock candidates while sparing benign single-editor cleanups.",
        width_in=5.25,
    )
    add_body(
        doc,
        "1) Temporal Snapshot: Data reflects one 30-day window (26 Nov – 26 Dec 2026); breaking news events can shift edit rates seasonally.  "
        "2) Observational Design & Selection Bias: Already-protected articles (53%) were locked historically due to past disruption, preventing causal attribution of protection effects without controlled longitudinal before/after tracking.  "
        "3) Single-Predictor OLS Scope: Simple linear regression explains 12.95% of edit variance; incorporating pageviews, breaking-news spikes, or multivariate models (Multiple Regression / Negative Binomial GLMs, outside MA301 Weeks 1–14 scope) would further improve predictive accuracy.  "
        "4) Finite Frame Generalization: Findings generalize to English Wikipedia's ~1,000 Level-3 Vital Articles, not obscure low-traffic stubs.",
        bold_prefix="Assumptions & Limitations: ",
    )

    # -----------------------------------------------------------------------
    # SECTION 6: REFERENCES & MANDATORY AI-USE DECLARATION
    # -----------------------------------------------------------------------
    add_section_heading(doc, "6. References & AI-Use Declaration")
    add_body(
        doc,
        "[1] Walpole, R. E., Myers, R. H., Myers, S. L., & Ye, K. (2016). Probability & Statistics for Engineers & Scientists (9th Ed.). Pearson.  "
        "[2] Mumtaz, M. (2026). MA301 Probability and Statistics Lecture Slides (Lectures 0–14) & CCP Guidelines. NIIT, Fall 2026.  "
        "[3] Wikimedia Foundation (2026). MediaWiki Action API (https://en.wikipedia.org/w/api.php) & Wikipedia:Vital articles/Level/3 (accessed 26 Dec 2026).  "
        "[4] English Wikipedia Community Policy: Wikipedia:Protection policy (WP:SEMI).  "
        "[5] NCEAC Complex Computing Problem (CCP) Attributes Framework (NED University adaptation).",
        space_after=2.5,
    )
    add_callout(
        doc,
        "AI-Use Declaration (Mandatory per CCP Guidelines §3.3):",
        "An AI coding assistant was used to help write the Python MediaWiki API data-collection script, Matplotlib visualization formatting, and document layout automation. Every observation in our 100-article dataset was fetched live from Wikipedia's official API without fabrication or modification; all statistical formulas, assumptions, critical-region steps, and policy interpretations were verified against Dr. Muhammad Mumtaz's MA301 Lectures 0–14 and are fully reproducible via src/collect_wikipedia_data.py and src/analyze_wikipedia_ccp.py.",
        bg=HEX_AMBER_BG,
        border=HEX_AMBER_BORDER,
    )

    doc.save(str(DOCX_PATH))
    print(f"Saved DOCX: {DOCX_PATH}")


def export_pdf_via_word_com() -> int:
    """Convert DOCX to PDF via Word COM automation and return exact page count."""
    ps_script = (
        f"$word = New-Object -ComObject Word.Application; "
        f"$word.Visible = $false; "
        f"$doc = $word.Documents.Open('{DOCX_PATH}'); "
        f"$pages = $doc.ComputeStatistics(2); "
        f"$doc.ExportAsFixedFormat('{PDF_PATH}', 17); "
        f"$doc.Close($false); "
        f"$word.Quit(); "
        f"Write-Output $pages"
    )
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        check=True,
    )
    pages = int(proc.stdout.strip().splitlines()[-1])
    print(f"Exported PDF: {PDF_PATH}  ({pages} pages)")
    return pages


def main() -> None:
    res = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    build_docx(res)
    pages = export_pdf_via_word_com()
    if 4 <= pages <= 6:
        print(f"PAGE COUNT CHECK: PASS ({pages} pages — strictly within 4–6 page CCP requirement!)")
    else:
        print(f"PAGE COUNT CHECK: WARNING ({pages} pages — target is 4–6 pages!)")


if __name__ == "__main__":
    main()

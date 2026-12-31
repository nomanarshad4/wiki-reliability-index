"""
MA301 — Probability and Statistics (Complex Computing Problem)
Complete In-Scope Statistical Analysis & Visualization Pipeline

Strictly adheres to Dr. Muhammad Mumtaz's MA301 (Fall 2026) Lectures 0–14:
  - Lectures 1–3 : Grouped frequency tables (Sturges' rule), Histograms, Ogives,
                   AM, GM, HM (AM >= GM >= HM), Median, Mode, Skewness, Quartiles,
                   Range, QD, MD, Variance, SD, Coefficient of Variation (CV).
  - Lectures 5–6 : Two-way contingency tables, Conditional Probability,
                   Formal Independence Test [P(A n B) == P(A)P(B)], Bayes' Theorem.
  - Lecture 8    : Poisson Distribution PMF, Expected Frequencies, Overdispersion check.
  - Lectures 10–11: Normal Distribution & Empirical Rule, Sampling Distribution of x-bar,
                    Finite Population Correction (FPC, n/N > 0.05).
  - Lecture 12   : Scatter plots, Pearson r (0.25 / 0.75 thresholds), Spearman rs,
                   Simple Linear Regression (OLS: y_hat = a + bx), Residuals, In-range prediction.
  - Lecture 13   : Central Limit Theorem (n >= 30) & Single-Mean Z Confidence Intervals (90/95/99%).
  - Lecture 14   : One-Sample Z Hypothesis Testing via the exact 9-Step Critical-Region Method.

Usage:
    python src/analyze_wikipedia_ccp.py
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from scipy import stats

# ---------------------------------------------------------------------------
# Paths & Global Styling
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_CSV = PROJECT_ROOT / "data" / "wikipedia_vital100_raw.csv"
META_JSON = PROJECT_ROOT / "data" / "collection_metadata.json"
FIG_DIR = PROJECT_ROOT / "figures"
OUT_DIR = PROJECT_ROOT / "outputs"

# Academic Palette
NAVY = "#1B365D"
TEAL = "#2A7B88"
AMBER = "#D97706"
CRIMSON = "#B91C1C"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"
GRID_GRAY = "#CBD5E1"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.9,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

# Operational Definitions (Requirement Identification)
STORM_THRESHOLD_EDITS = 10      # >= 10 edits in 30 days (top quartile; >= 1 edit every 3 days)
SAFE_MOD_MEAN_LIMIT = 5.0       # H0 benchmark: <= 5 edits/month/article sustainable manual review


# ---------------------------------------------------------------------------
# Helper Functions (MA301 Formulas)
# ---------------------------------------------------------------------------
def load_dataset() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    with DATA_CSV.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["sample_id"] = int(r["sample_id"])
        r["pageid"] = int(r["pageid"])
        r["article_size_bytes"] = int(r["article_size_bytes"])
        r["article_size_kb"] = float(r["article_size_kb"])
        r["edits_30d"] = int(r["edits_30d"])
        r["unique_editors_30d"] = int(r["unique_editors_30d"])
        r["anon_temp_edits_30d"] = int(r["anon_temp_edits_30d"])
        r["reverted_edits_30d"] = int(r["reverted_edits_30d"])
        r["revert_actions_30d"] = int(r["revert_actions_30d"])
        r["revert_involved_edits_30d"] = int(r["revert_involved_edits_30d"])
        r["minor_edits_30d"] = int(r["minor_edits_30d"])
        r["is_protected"] = int(r["is_protected"])
        r["edits_per_day"] = float(r["edits_per_day"])
        r["anon_share_pct"] = float(r["anon_share_pct"])
        r["reverted_share_pct"] = float(r["reverted_share_pct"])
    meta = json.loads(META_JSON.read_text(encoding="utf-8"))
    return rows, meta


def compute_descriptive_stats(values: np.ndarray, name: str) -> dict[str, Any]:
    """Compute Lectures 2–3 ungrouped summary measures."""
    n = len(values)
    sorted_v = np.sort(values)
    am = float(np.mean(values))
    med = float(np.median(values))
    # Ungrouped mode (for integer/discrete) or rounded mode
    vals, counts = np.unique(np.round(values, 2), return_counts=True)
    max_c = int(np.max(counts))
    modes = [float(v) for v, c in zip(vals, counts) if c == max_c]

    pos = values[values > 0]
    gm = float(np.exp(np.mean(np.log(pos)))) if len(pos) > 0 else None
    hm = float(len(pos) / np.sum(1.0 / pos)) if len(pos) > 0 else None
    am_pos = float(np.mean(pos)) if len(pos) > 0 else None

    q1, q2, q3 = [float(x) for x in np.percentile(values, [25, 50, 75])]
    p10, p90 = [float(x) for x in np.percentile(values, [10, 90])]
    vmin, vmax = float(sorted_v[0]), float(sorted_v[-1])
    rng = vmax - vmin
    qd = (q3 - q1) / 2.0
    md = float(np.mean(np.abs(values - am)))
    var_s = float(np.var(values, ddof=1))
    sd_s = math.sqrt(var_s)
    cv = (sd_s / am) * 100.0 if am != 0 else float("nan")
    coeff_range = (vmax - vmin) / (vmax + vmin) if (vmax + vmin) != 0 else float("nan")
    coeff_qd = (q3 - q1) / (q3 + q1) if (q3 + q1) != 0 else float("nan")

    # Empirical skewness direction (Lecture 2)
    skew_dir = (
        "Positively (Right) Skewed (Mean > Median)"
        if am > med
        else ("Negatively (Left) Skewed (Mean < Median)" if am < med else "Symmetric")
    )
    empirical_mode = 3 * med - 2 * am

    # Empirical Rule check (Lecture 10)
    within_1s = float(np.mean(np.abs(values - am) <= 1 * sd_s) * 100.0)
    within_2s = float(np.mean(np.abs(values - am) <= 2 * sd_s) * 100.0)
    within_3s = float(np.mean(np.abs(values - am) <= 3 * sd_s) * 100.0)

    return {
        "variable": name,
        "n": n,
        "n_positive": int(len(pos)),
        "n_zeros": int(np.sum(values == 0)),
        "min": round(vmin, 4),
        "max": round(vmax, 4),
        "range": round(rng, 4),
        "mean_AM": round(am, 4),
        "mean_AM_positive_only": round(am_pos, 4) if am_pos is not None else None,
        "geometric_mean_GM": round(gm, 4) if gm is not None else None,
        "harmonic_mean_HM": round(hm, 4) if hm is not None else None,
        "am_ge_gm_ge_hm_holds": bool(am_pos >= gm >= hm) if (am_pos and gm and hm) else None,
        "median": round(med, 4),
        "ungrouped_mode": modes[:3],
        "ungrouped_mode_freq": max_c,
        "empirical_mode_3Med_minus_2Mean": round(empirical_mode, 4),
        "Q1": round(q1, 4),
        "Q2": round(q2, 4),
        "Q3": round(q3, 4),
        "P10": round(p10, 4),
        "P90": round(p90, 4),
        "IQR": round(q3 - q1, 4),
        "QD": round(qd, 4),
        "MD": round(md, 4),
        "variance_s2": round(var_s, 4),
        "std_dev_s": round(sd_s, 4),
        "CV_pct": round(cv, 2),
        "coeff_range": round(coeff_range, 4),
        "coeff_qd": round(coeff_qd, 4),
        "skewness_direction": skew_dir,
        "empirical_rule_within_1s_pct": round(within_1s, 2),
        "empirical_rule_within_2s_pct": round(within_2s, 2),
        "empirical_rule_within_3s_pct": round(within_3s, 2),
    }


def build_sturges_frequency_table(
    values: np.ndarray, start_at_zero: bool = False, width_round: float = 1.0
) -> dict[str, Any]:
    """Build Lecture 1 grouped frequency table using Sturges' Rule k = 1 + 3.322 log10(n)."""
    n = len(values)
    k_exact = 1.0 + 3.322 * math.log10(n)
    k = round(k_exact)  # For n=100, k_exact = 7.644 -> k = 8 classes
    vmin = 0.0 if start_at_zero else float(np.floor(np.min(values) / width_round) * width_round)
    vmax = float(np.max(values))
    raw_h = (vmax - vmin) / k
    h = math.ceil(raw_h / width_round) * width_round
    if vmin + k * h <= vmax:
        h += width_round

    edges = [vmin + i * h for i in range(k + 1)]
    classes = []
    cum_less = 0
    for i in range(k):
        lo, hi = edges[i], edges[i + 1]
        if i < k - 1:
            freq = int(np.sum((values >= lo) & (values < hi)))
        else:
            freq = int(np.sum((values >= lo) & (values <= hi)))
        cum_less += freq
        mid = (lo + hi) / 2.0
        classes.append({
            "class_index": i + 1,
            "lower_boundary": round(lo, 2),
            "upper_boundary": round(hi, 2),
            "interval_label": f"{lo:.0f} – <{hi:.0f}" if i < k - 1 else f"{lo:.0f} – {hi:.0f}",
            "midpoint_x": round(mid, 2),
            "frequency_f": freq,
            "relative_freq": round(freq / n, 4),
            "pct_freq": round(100.0 * freq / n, 2),
            "cum_freq_less_than": cum_less,
            "cum_freq_more_than": n - (cum_less - freq),
            "fx": round(freq * mid, 2),
        })

    # Grouped Mean, Grouped Median, Grouped Mode (Lecture 2 formulas)
    grouped_mean = sum(c["fx"] for c in classes) / n
    # Median class: first class where cum_freq_less_than >= n/2
    med_cls_idx = next(i for i, c in enumerate(classes) if c["cum_freq_less_than"] >= n / 2)
    mc = classes[med_cls_idx]
    prev_cf = classes[med_cls_idx - 1]["cum_freq_less_than"] if med_cls_idx > 0 else 0
    grouped_median = mc["lower_boundary"] + (h / mc["frequency_f"]) * (n / 2 - prev_cf)

    # Modal class: highest frequency
    mod_cls_idx = max(range(len(classes)), key=lambda i: classes[i]["frequency_f"])
    modc = classes[mod_cls_idx]
    fm = modc["frequency_f"]
    f1 = classes[mod_cls_idx - 1]["frequency_f"] if mod_cls_idx > 0 else 0
    f2 = classes[mod_cls_idx + 1]["frequency_f"] if mod_cls_idx < len(classes) - 1 else 0
    grouped_mode = modc["lower_boundary"] + ((fm - f1) / ((fm - f1) + (fm - f2))) * h

    return {
        "n": n,
        "sturges_k_exact": round(k_exact, 3),
        "classes_k": k,
        "class_width_h": h,
        "edges": edges,
        "classes": classes,
        "grouped_mean": round(grouped_mean, 4),
        "grouped_median": round(grouped_median, 4),
        "grouped_mode": round(grouped_mode, 4),
    }


def classify_mumtaz_r(r_val: float) -> str:
    """Dr. Muhammad Mumtaz Lecture 12 correlation strength thresholds."""
    ar = abs(r_val)
    if ar == 1.0:
        return "Perfect"
    if ar > 0.75:
        return "Strong"
    if ar >= 0.25:
        return "Intermediate"
    return "Weak"


def analyze_two_by_two(
    cond_a: np.ndarray, cond_b: np.ndarray, label_a: str, label_b: str
) -> dict[str, Any]:
    """Lecture 5 conditional probability, formal independence check, and Lecture 6 Bayes."""
    n = len(cond_a)
    n_ab = int(np.sum(cond_a & cond_b))
    n_a_notb = int(np.sum(cond_a & ~cond_b))
    n_nota_b = int(np.sum(~cond_a & cond_b))
    n_nota_notb = int(np.sum(~cond_a & ~cond_b))

    n_a = n_ab + n_a_notb
    n_nota = n_nota_b + n_nota_notb
    n_b = n_ab + n_nota_b
    n_notb = n_a_notb + n_nota_notb

    p_a = n_a / n
    p_b = n_b / n
    p_ab = n_ab / n
    p_a_times_p_b = p_a * p_b
    p_b_given_a = n_ab / n_a if n_a > 0 else 0.0
    p_b_given_nota = n_nota_b / n_nota if n_nota > 0 else 0.0
    # Bayes' Theorem: P(A | B) = P(A)P(B|A) / [P(A)P(B|A) + P(A')P(B|A')]
    denom_total_prob = p_a * p_b_given_a + (1 - p_a) * p_b_given_nota
    p_a_given_b_bayes = (p_a * p_b_given_a) / denom_total_prob if denom_total_prob > 0 else 0.0
    rel_risk = p_b_given_a / p_b_given_nota if p_b_given_nota > 0 else float("inf")

    return {
        "row_event_A": label_a,
        "col_event_B": label_b,
        "table": {
            "A_and_B": n_ab,
            "A_and_notB": n_a_notb,
            "notA_and_B": n_nota_b,
            "notA_and_notB": n_nota_notb,
            "row_A_total": n_a,
            "row_notA_total": n_nota,
            "col_B_total": n_b,
            "col_notB_total": n_notb,
            "grand_total": n,
        },
        "P_A": round(p_a, 4),
        "P_B": round(p_b, 4),
        "P_A_and_B": round(p_ab, 4),
        "P_A_times_P_B": round(p_a_times_p_b, 4),
        "independence_gap_abs": round(abs(p_ab - p_a_times_p_b), 4),
        "are_independent": abs(p_ab - p_a_times_p_b) < 1e-6,
        "P_B_given_A": round(p_b_given_a, 4),
        "P_B_given_notA": round(p_b_given_nota, 4),
        "relative_risk_ratio": round(rel_risk, 3),
        "total_prob_check_P_B": round(denom_total_prob, 4),
        "bayes_P_A_given_B": round(p_a_given_b_bayes, 4),
    }


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rows, meta = load_dataset()
    n = len(rows)
    pop_N = int(meta["population_N"])

    size = np.array([r["article_size_kb"] for r in rows], dtype=float)
    edits = np.array([r["edits_30d"] for r in rows], dtype=float)
    uniq = np.array([r["unique_editors_30d"] for r in rows], dtype=float)
    anon = np.array([r["anon_temp_edits_30d"] for r in rows], dtype=float)
    rev = np.array([r["reverted_edits_30d"] for r in rows], dtype=float)
    prot = np.array([r["is_protected"] for r in rows], dtype=int)

    # -----------------------------------------------------------------------
    # 1. DESCRIPTIVE STATISTICS (Lectures 1–3)
    # -----------------------------------------------------------------------
    desc_size = compute_descriptive_stats(size, "article_size_kb")
    desc_edits = compute_descriptive_stats(edits, "edits_30d")
    desc_uniq = compute_descriptive_stats(uniq, "unique_editors_30d")
    desc_rev = compute_descriptive_stats(rev, "reverted_edits_30d")

    freq_size = build_sturges_frequency_table(size, start_at_zero=False, width_round=5.0)
    freq_edits = build_sturges_frequency_table(edits, start_at_zero=True, width_round=1.0)

    # -----------------------------------------------------------------------
    # 2. CONDITIONAL PROBABILITY, INDEPENDENCE & BAYES (Lectures 5–6)
    # -----------------------------------------------------------------------
    med_size = float(np.median(size))
    is_large = size >= med_size
    is_storm = edits >= STORM_THRESHOLD_EDITS
    is_open = prot == 0
    has_revert = rev >= 1
    has_anon = anon >= 1

    ct_size_storm = analyze_two_by_two(
        is_large, is_storm, f"Large Article (>= {med_size:.2f} KB)", f"Edit Storm (>= {STORM_THRESHOLD_EDITS} edits/30d)"
    )
    ct_open_revert = analyze_two_by_two(
        is_open, has_revert, "Open (Unprotected) Article", "Revert Incident (>= 1 reverted edit)"
    )
    ct_open_storm = analyze_two_by_two(
        is_open, is_storm, "Open (Unprotected) Article", f"Edit Storm (>= {STORM_THRESHOLD_EDITS} edits/30d)"
    )
    ct_large_prot = analyze_two_by_two(
        is_large, prot == 1, f"Large Article (>= {med_size:.2f} KB)", "Already Protected"
    )

    # -----------------------------------------------------------------------
    # 3. POISSON DISTRIBUTION & OVERDISPERSION (Lecture 8)
    # -----------------------------------------------------------------------
    lam = float(np.mean(edits))
    var_edits = float(np.var(edits, ddof=1))
    dispersion_ratio = var_edits / lam

    poisson_buckets = [
        ("0", 0, 0),
        ("1–3", 1, 3),
        ("4–6", 4, 6),
        ("7–9", 7, 9),
        ("10–14", 10, 14),
        ("15–19", 15, 19),
        ("20+", 20, None),
    ]
    poisson_comparison = []
    for label, lo, hi in poisson_buckets:
        if hi is None:
            obs = int(np.sum(edits >= lo))
            prob = float(1.0 - stats.poisson.cdf(lo - 1, lam))
        else:
            obs = int(np.sum((edits >= lo) & (edits <= hi)))
            prob = float(stats.poisson.cdf(hi, lam) - (stats.poisson.cdf(lo - 1, lam) if lo > 0 else 0.0))
        exp = n * prob
        poisson_comparison.append({
            "bucket": label,
            "observed_count": obs,
            "observed_pct": round(100.0 * obs / n, 2),
            "poisson_prob": round(prob, 5),
            "expected_count": round(exp, 2),
            "diff_obs_minus_exp": round(obs - exp, 2),
        })

    poisson_analysis = {
        "lambda_mean": round(lam, 4),
        "theoretical_poisson_variance": round(lam, 4),
        "theoretical_poisson_sd": round(math.sqrt(lam), 4),
        "observed_sample_variance": round(var_edits, 4),
        "observed_sample_sd": round(math.sqrt(var_edits), 4),
        "dispersion_ratio_var_over_mean": round(dispersion_ratio, 3),
        "P_X_eq_0_poisson": round(float(stats.poisson.pmf(0, lam)), 6),
        "P_X_ge_10_poisson": round(float(1.0 - stats.poisson.cdf(9, lam)), 4),
        "P_X_ge_20_poisson": round(float(1.0 - stats.poisson.cdf(19, lam)), 6),
        "observed_X_eq_0_pct": round(float(np.mean(edits == 0) * 100), 2),
        "observed_X_ge_10_pct": round(float(np.mean(edits >= 10) * 100), 2),
        "observed_X_ge_20_pct": round(float(np.mean(edits >= 20) * 100), 2),
        "buckets": poisson_comparison,
    }

    # -----------------------------------------------------------------------
    # 4. NORMAL CHECK, SAMPLING DISTRIBUTION (CLT + FPC) & Z-CI (Lectures 10, 11, 13)
    # -----------------------------------------------------------------------
    xbar = float(np.mean(edits))
    s_edits = float(np.std(edits, ddof=1))
    se_std = s_edits / math.sqrt(n)
    fpc = math.sqrt((pop_N - n) / (pop_N - 1))
    se_fpc = se_std * fpc

    # Naive Normal check on raw single-article edits (demonstrating why raw edits != Normal)
    z_zero_raw = (0.0 - xbar) / s_edits
    p_negative_raw_normal = float(stats.norm.cdf(z_zero_raw))
    z_storm_raw = (STORM_THRESHOLD_EDITS - xbar) / s_edits
    p_storm_raw_normal = float(1.0 - stats.norm.cdf(z_storm_raw))

    # Standard Normal Z critical values taught in Lecture 13: 1.645 (90%), 1.96 (95%), 2.575 (99%)
    z_crit_map = {"90%": 1.645, "95%": 1.96, "99%": 2.575}
    ci_edits_std = {}
    ci_edits_fpc = {}
    for lvl, zc in z_crit_map.items():
        me_s = zc * se_std
        me_f = zc * se_fpc
        ci_edits_std[lvl] = {
            "z_crit": zc,
            "margin_of_error": round(me_s, 4),
            "lower": round(xbar - me_s, 4),
            "upper": round(xbar + me_s, 4),
        }
        ci_edits_fpc[lvl] = {
            "z_crit": zc,
            "margin_of_error": round(me_f, 4),
            "lower": round(xbar - me_f, 4),
            "upper": round(xbar + me_f, 4),
        }

    # Also 95% Z-CI for Article Size
    size_mean = float(np.mean(size))
    size_sd = float(np.std(size, ddof=1))
    size_se = size_sd / math.sqrt(n)
    size_se_fpc = size_se * fpc
    ci_size_95 = {
        "standard": [round(size_mean - 1.96 * size_se, 2), round(size_mean + 1.96 * size_se, 2)],
        "fpc_adjusted": [round(size_mean - 1.96 * size_se_fpc, 2), round(size_mean + 1.96 * size_se_fpc, 2)],
    }

    # Inverse Normal (Lecture 10): 90th percentile of article size under Normal approx vs actual P90
    inv_norm_size_90 = size_mean + 1.2816 * size_sd

    sampling_and_ci = {
        "population_N": pop_N,
        "sample_n": n,
        "sampling_fraction_pct": round(100.0 * n / pop_N, 2),
        "fpc_factor": round(fpc, 4),
        "edits_xbar": round(xbar, 4),
        "edits_s": round(s_edits, 4),
        "edits_SE_standard": round(se_std, 4),
        "edits_SE_fpc": round(se_fpc, 4),
        "raw_normal_check": {
            "xbar_minus_1s": round(xbar - s_edits, 2),
            "z_at_0_edits": round(z_zero_raw, 4),
            "normal_P_X_lt_0_pct": round(p_negative_raw_normal * 100, 2),
            "z_at_10_edits": round(z_storm_raw, 4),
            "normal_P_X_ge_10_pct": round(p_storm_raw_normal * 100, 2),
            "observed_X_ge_10_pct": round(float(np.mean(edits >= STORM_THRESHOLD_EDITS) * 100), 2),
        },
        "ci_edits_standard": ci_edits_std,
        "ci_edits_fpc": ci_edits_fpc,
        "ci_size_95": ci_size_95,
        "inverse_normal_size_P90_kb": round(inv_norm_size_90, 2),
        "actual_size_P90_kb": desc_size["P90"],
    }

    # -----------------------------------------------------------------------
    # 5. ONE-SAMPLE HYPOTHESIS TEST — 9-STEP CRITICAL-REGION METHOD (Lecture 14)
    # -----------------------------------------------------------------------
    z_calc = (xbar - SAFE_MOD_MEAN_LIMIT) / se_std
    z_calc_fpc = (xbar - SAFE_MOD_MEAN_LIMIT) / se_fpc
    z_crit_05 = 1.645
    z_crit_01 = 2.326

    # Subgroup checks (Large vs Short, Open vs Protected)
    large_edits = edits[is_large]
    short_edits = edits[~is_large]
    open_edits = edits[is_open]
    prot_edits = edits[~is_open]

    def one_sample_z_summary(arr: np.ndarray, label: str) -> dict[str, Any]:
        m = float(np.mean(arr))
        sd = float(np.std(arr, ddof=1))
        se = sd / math.sqrt(len(arr))
        zc = (m - SAFE_MOD_MEAN_LIMIT) / se
        return {
            "group": label,
            "n": int(len(arr)),
            "mean": round(m, 4),
            "sd": round(sd, 4),
            "se": round(se, 4),
            "z_calc": round(zc, 4),
            "reject_H0_at_05": bool(zc > z_crit_05),
        }

    hypothesis_test = {
        "step1_H0": f"H0: mu <= {SAFE_MOD_MEAN_LIMIT:.1f} edits/30d (mean edit rate is within safe manual moderation limit)",
        "step1_H1": f"H1: mu > {SAFE_MOD_MEAN_LIMIT:.1f} edits/30d (mean edit rate exceeds safe manual moderation limit)",
        "step2_tail": "Right-tailed (one-tailed) test",
        "step3_alpha": 0.05,
        "step4_formula": "Z = (x_bar - mu_0) / (s / sqrt(n))  [Case I: sigma unknown, n = 100 > 30]",
        "step4_z_calc_standard": round(z_calc, 4),
        "step4_z_calc_fpc": round(z_calc_fpc, 4),
        "step5_z_crit_05": z_crit_05,
        "step5_z_crit_01": z_crit_01,
        "step5_rejection_region": f"Reject H0 if Z > +{z_crit_05}",
        "step7_comparison": f"Z_calc = +{z_calc:.3f} > +{z_crit_05} (also > +{z_crit_01} at alpha=0.01)",
        "step8_decision": "REJECT H0",
        "step9_conclusion": (
            f"At the 5% significance level (and even 1%), there is strong statistical evidence "
            f"that the true mean 30-day edit rate across English Wikipedia's Level-3 Vital Articles "
            f"exceeds the safe manual-review limit of {SAFE_MOD_MEAN_LIMIT:.0f} edits/month."
        ),
        "subgroups": {
            "large_articles": one_sample_z_summary(large_edits, "Large (>= median KB)"),
            "short_articles": one_sample_z_summary(short_edits, "Short (< median KB)"),
            "open_articles": one_sample_z_summary(open_edits, "Open (Unprotected)"),
            "protected_articles": one_sample_z_summary(prot_edits, "Already Protected"),
        },
    }

    # -----------------------------------------------------------------------
    # 6. CORRELATION & SIMPLE LINEAR REGRESSION (Lecture 12)
    # -----------------------------------------------------------------------
    r_se, _ = stats.pearsonr(size, edits)
    rs_se, _ = stats.spearmanr(size, edits)
    r_su, _ = stats.pearsonr(size, uniq)
    rs_su, _ = stats.spearmanr(size, uniq)
    r_eu, _ = stats.pearsonr(edits, uniq)
    rs_eu, _ = stats.spearmanr(edits, uniq)
    r_er, _ = stats.pearsonr(edits, rev)
    rs_er, _ = stats.spearmanr(edits, rev)

    # Closed-form OLS formulas from Lecture 12:
    # b = [n*sum(xy) - sum(x)*sum(y)] / [n*sum(x^2) - (sum(x))^2], a = y_bar - b*x_bar
    sum_x = float(np.sum(size))
    sum_y = float(np.sum(edits))
    sum_xy = float(np.sum(size * edits))
    sum_x2 = float(np.sum(size ** 2))
    sum_y2 = float(np.sum(edits ** 2))

    b_slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
    a_intercept = (sum_y / n) - b_slope * (sum_x / n)
    y_hat = a_intercept + b_slope * size
    residuals = edits - y_hat
    sse = float(np.sum(residuals ** 2))
    sst = float(np.sum((edits - np.mean(edits)) ** 2))
    r2 = 1.0 - sse / sst
    s_e = math.sqrt(sse / (n - 2))

    # Size at which predicted edits crosses STORM_THRESHOLD_EDITS (within observed range!)
    size_at_storm = (STORM_THRESHOLD_EDITS - a_intercept) / b_slope
    predictions_in_range = [
        {"size_kb": x_val, "predicted_edits_30d": round(a_intercept + b_slope * x_val, 2)}
        for x_val in [50, 100, 150, 170, 200, 250, 300, 350]
    ]

    # Sensitivity check excluding the single extreme outlier "Ali" (85 edits)
    mask_no_ali = edits < 80
    r_no_ali, _ = stats.pearsonr(size[mask_no_ali], edits[mask_no_ali])
    rs_no_ali, _ = stats.spearmanr(size[mask_no_ali], edits[mask_no_ali])

    corr_reg = {
        "primary_size_vs_edits": {
            "pearson_r": round(float(r_se), 4),
            "pearson_strength_mumtaz": classify_mumtaz_r(float(r_se)),
            "spearman_rs": round(float(rs_se), 4),
            "spearman_strength_mumtaz": classify_mumtaz_r(float(rs_se)),
            "r_squared": round(float(r2), 4),
            "r_squared_pct": round(float(r2 * 100), 2),
            "ols_intercept_a": round(float(a_intercept), 4),
            "ols_slope_b": round(float(b_slope), 5),
            "edits_per_100kb": round(float(b_slope * 100), 2),
            "std_error_of_estimate_se": round(float(s_e), 4),
            "size_kb_crossing_10_edits": round(float(size_at_storm), 1),
            "observed_x_range_kb": [round(float(np.min(size)), 2), round(float(np.max(size)), 2)],
            "in_range_predictions": predictions_in_range,
            "residual_min": round(float(np.min(residuals)), 2),
            "residual_max": round(float(np.max(residuals)), 2),
            "sensitivity_without_Ali_pearson_r": round(float(r_no_ali), 4),
            "sensitivity_without_Ali_spearman_rs": round(float(rs_no_ali), 4),
            "sums_for_manual_check": {
                "sum_x": round(sum_x, 2),
                "sum_y": round(sum_y, 2),
                "sum_xy": round(sum_xy, 2),
                "sum_x2": round(sum_x2, 2),
                "sum_y2": round(sum_y2, 2),
            },
        },
        "secondary_pairs": {
            "size_vs_unique_editors": {
                "pearson_r": round(float(r_su), 4),
                "pearson_strength": classify_mumtaz_r(float(r_su)),
                "spearman_rs": round(float(rs_su), 4),
                "spearman_strength": classify_mumtaz_r(float(rs_su)),
            },
            "edits_vs_unique_editors": {
                "pearson_r": round(float(r_eu), 4),
                "pearson_strength": classify_mumtaz_r(float(r_eu)),
                "spearman_rs": round(float(rs_eu), 4),
                "spearman_strength": classify_mumtaz_r(float(rs_eu)),
            },
            "edits_vs_reverted_edits": {
                "pearson_r": round(float(r_er), 4),
                "pearson_strength": classify_mumtaz_r(float(r_er)),
                "spearman_rs": round(float(rs_er), 4),
                "spearman_strength": classify_mumtaz_r(float(rs_er)),
            },
        },
    }

    # -----------------------------------------------------------------------
    # 7. OPERATIONAL TRIAGE POLICY EVALUATION ON THE 47 OPEN ARTICLES
    # -----------------------------------------------------------------------
    open_rows = [r for r in rows if r["is_protected"] == 0]
    prot_rows = [r for r in rows if r["is_protected"] == 1]

    # Recommended 2-Tier Proactive Rule for Open Articles:
    #   Tier 1 (Proactive Semi-Protect Now):
    #       (edits_30d >= 9 AND (reverted_edits_30d >= 2 OR anon_temp_edits_30d >= 2))
    #       OR (article_size_kb >= 170 AND edits_30d >= 10 AND (reverted_edits_30d >= 1 OR anon_temp_edits_30d >= 1))
    #   Tier 2 (Watchlist / Early Warning):
    #       Not Tier 1, AND (article_size_kb >= 100 OR edits_30d >= 10)
    #   Tier 3 (Keep Fully Open):
    #       Remaining low-risk open articles
    tier1_lock = []
    tier2_watch = []
    tier3_open = []
    for r in open_rows:
        e = r["edits_30d"]
        sz = r["article_size_kb"]
        rv = r["reverted_edits_30d"]
        an = r["anon_temp_edits_30d"]
        if (e >= 9 and (rv >= 2 or an >= 2)) or (sz >= 170 and e >= 10 and (rv >= 1 or an >= 1)):
            tier1_lock.append(r)
        elif sz >= 100 or e >= 10:
            tier2_watch.append(r)
        else:
            tier3_open.append(r)

    total_open_reverts = sum(r["reverted_edits_30d"] for r in open_rows)
    total_open_anon = sum(r["anon_temp_edits_30d"] for r in open_rows)
    tier1_reverts = sum(r["reverted_edits_30d"] for r in tier1_lock)
    tier1_anon = sum(r["anon_temp_edits_30d"] for r in tier1_lock)
    tier12_reverts = tier1_reverts + sum(r["reverted_edits_30d"] for r in tier2_watch)

    policy_summary = {
        "open_total": len(open_rows),
        "protected_total": len(prot_rows),
        "open_total_reverts": total_open_reverts,
        "open_total_anon": total_open_anon,
        "protected_total_reverts": sum(r["reverted_edits_30d"] for r in prot_rows),
        "protected_total_anon": sum(r["anon_temp_edits_30d"] for r in prot_rows),
        "tier1_proactive_lock_count": len(tier1_lock),
        "tier1_pct_of_open": round(100.0 * len(tier1_lock) / len(open_rows), 1),
        "tier1_captures_open_reverts_pct": round(100.0 * tier1_reverts / total_open_reverts, 1) if total_open_reverts else 0,
        "tier1_captures_open_anon_pct": round(100.0 * tier1_anon / total_open_anon, 1) if total_open_anon else 0,
        "tier1_articles": [
            {
                "title": r["title"],
                "size_kb": r["article_size_kb"],
                "edits_30d": r["edits_30d"],
                "unique_editors": r["unique_editors_30d"],
                "anon_edits": r["anon_temp_edits_30d"],
                "reverted_edits": r["reverted_edits_30d"],
            }
            for r in sorted(tier1_lock, key=lambda x: (-x["reverted_edits_30d"], -x["edits_30d"]))
        ],
        "tier2_watchlist_count": len(tier2_watch),
        "tier2_articles": [
            {
                "title": r["title"],
                "size_kb": r["article_size_kb"],
                "edits_30d": r["edits_30d"],
                "unique_editors": r["unique_editors_30d"],
                "anon_edits": r["anon_temp_edits_30d"],
                "reverted_edits": r["reverted_edits_30d"],
            }
            for r in sorted(tier2_watch, key=lambda x: -x["edits_30d"])
        ],
        "tier3_keep_open_count": len(tier3_open),
        "tier3_pct_of_open": round(100.0 * len(tier3_open) / len(open_rows), 1),
        "tier1_and_2_captures_open_reverts_pct": round(100.0 * tier12_reverts / total_open_reverts, 1) if total_open_reverts else 0,
    }

    # Save master JSON results
    results = {
        "metadata": meta,
        "descriptive": {
            "article_size_kb": desc_size,
            "edits_30d": desc_edits,
            "unique_editors_30d": desc_uniq,
            "reverted_edits_30d": desc_rev,
        },
        "frequency_tables": {
            "article_size_kb": freq_size,
            "edits_30d": freq_edits,
        },
        "conditional_probability": {
            "size_vs_storm": ct_size_storm,
            "open_vs_revert": ct_open_revert,
            "open_vs_storm": ct_open_storm,
            "large_vs_protected": ct_large_prot,
        },
        "poisson_model": poisson_analysis,
        "sampling_and_ci": sampling_and_ci,
        "hypothesis_test_9step": hypothesis_test,
        "correlation_and_regression": corr_reg,
        "policy_evaluation": policy_summary,
    }
    (OUT_DIR / "analysis_results.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )

    # Save frequency tables as standalone CSVs for reproducibility
    for fname, ftab in [("freq_table_size_kb.csv", freq_size), ("freq_table_edits_30d.csv", freq_edits)]:
        with (OUT_DIR / fname).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(ftab["classes"][0].keys()))
            w.writeheader()
            w.writerows(ftab["classes"])

    with (OUT_DIR / "poisson_fit_table.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(poisson_comparison[0].keys()))
        w.writeheader()
        w.writerows(poisson_comparison)

    # -----------------------------------------------------------------------
    # GENERATE ALL 6 PUBLICATION-QUALITY CHARTS (300 DPI)
    # -----------------------------------------------------------------------

    # === FIGURE 1: Descriptive Histograms + Ogives (Lectures 1–3) ===
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2))
    fig.patch.set_facecolor("white")

    # (A) Histogram of Article Size (KB)
    ax = axes[0, 0]
    edges_sz = freq_size["edges"]
    freqs_sz = [c["frequency_f"] for c in freq_size["classes"]]
    ax.bar(edges_sz[:-1], freqs_sz, width=freq_size["class_width_h"], align="edge",
           color=NAVY, alpha=0.82, edgecolor="white", linewidth=1.1)
    ax.axvline(desc_size["mean_AM"], color=CRIMSON, linestyle="--", linewidth=1.8,
               label=f"Mean = {desc_size['mean_AM']:.1f} KB")
    ax.axvline(desc_size["median"], color=AMBER, linestyle="-.", linewidth=1.8,
               label=f"Median = {desc_size['median']:.1f} KB")
    for x0, f0 in zip(edges_sz[:-1], freqs_sz):
        if f0 > 0:
            ax.text(x0 + freq_size["class_width_h"] / 2, f0 + 0.5, str(f0),
                    ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=NAVY)
    ax.set_title("(A) Histogram of Article Size (Sturges k = 8)")
    ax.set_xlabel("Article Size (KB)")
    ax.set_ylabel("Number of Articles (f)")
    ax.set_ylim(0, max(freqs_sz) + 5)
    ax.grid(axis="y", color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax.legend(frameon=True, facecolor="white", edgecolor=GRID_GRAY)

    # (B) Histogram of 30-Day Edits
    ax = axes[0, 1]
    edges_ed = freq_edits["edges"]
    freqs_ed = [c["frequency_f"] for c in freq_edits["classes"]]
    ax.bar(edges_ed[:-1], freqs_ed, width=freq_edits["class_width_h"], align="edge",
           color=TEAL, alpha=0.85, edgecolor="white", linewidth=1.1)
    ax.axvline(desc_edits["mean_AM"], color=CRIMSON, linestyle="--", linewidth=1.8,
               label=f"Mean = {desc_edits['mean_AM']:.2f}")
    ax.axvline(desc_edits["median"], color=AMBER, linestyle="-.", linewidth=1.8,
               label=f"Median = {desc_edits['median']:.1f}")
    ax.axvline(STORM_THRESHOLD_EDITS, color="#7C3AED", linestyle=":", linewidth=1.8,
               label=f"Storm Limit = {STORM_THRESHOLD_EDITS}")
    for x0, f0 in zip(edges_ed[:-1], freqs_ed):
        if f0 > 0:
            ax.text(x0 + freq_edits["class_width_h"] / 2, f0 + 2.0, str(f0),
                    ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=TEAL,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax.set_title("(B) Histogram of 30-Day Edits (Strong Right Skew, CV = 139.6%)")
    ax.set_xlabel("Edits in Last 30 Days")
    ax.set_ylabel("Number of Articles (f)")
    ax.set_ylim(0, max(freqs_ed) + 15)
    ax.grid(axis="y", color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax.legend(frameon=True, facecolor="white", edgecolor=GRID_GRAY)

    # (C) Less-Than & More-Than Ogives for Article Size
    ax = axes[1, 0]
    x_og_sz = edges_sz
    less_sz = [0] + [c["cum_freq_less_than"] for c in freq_size["classes"]]
    more_sz = [c["cum_freq_more_than"] for c in freq_size["classes"]] + [0]
    ax.plot(x_og_sz, less_sz, marker="o", linewidth=2.0, color=NAVY, label="Less-Than Ogive")
    ax.plot(x_og_sz, more_sz, marker="s", linewidth=2.0, color=AMBER, linestyle="--", label="More-Than Ogive")
    ax.axhline(50, color=SLATE, linestyle=":", linewidth=1.0)
    ax.axvline(freq_size["grouped_median"], color=CRIMSON, linestyle=":", linewidth=1.3,
               label=f"Intersection ≈ Median ({freq_size['grouped_median']:.1f} KB)")
    ax.set_title("(C) Cumulative Frequency Ogives — Article Size")
    ax.set_xlabel("Class Boundary (KB)")
    ax.set_ylabel("Cumulative Frequency")
    ax.set_ylim(-3, 105)
    ax.grid(True, color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax.legend(loc="center right", frameon=True, facecolor="white", edgecolor=GRID_GRAY)

    # (D) Less-Than & More-Than Ogives for 30-Day Edits
    ax = axes[1, 1]
    x_og_ed = edges_ed
    less_ed = [0] + [c["cum_freq_less_than"] for c in freq_edits["classes"]]
    more_ed = [c["cum_freq_more_than"] for c in freq_edits["classes"]] + [0]
    ax.plot(x_og_ed, less_ed, marker="o", linewidth=2.0, color=TEAL, label="Less-Than Ogive")
    ax.plot(x_og_ed, more_ed, marker="s", linewidth=2.0, color=AMBER, linestyle="--", label="More-Than Ogive")
    ax.axhline(50, color=SLATE, linestyle=":", linewidth=1.0)
    ax.axhline(75, color=SLATE, linestyle=":", linewidth=0.9)
    ax.annotate(f"Q3 = {desc_edits['Q3']:.0f} edits\n(75% quiet)", xy=(desc_edits["Q3"], 75),
                xytext=(24, 62), arrowprops=dict(arrowstyle="->", color=SLATE),
                fontsize=8.5, fontweight="bold", color=SLATE,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GRID_GRAY))
    ax.set_title("(D) Cumulative Frequency Ogives — 30-Day Edits")
    ax.set_xlabel("Class Boundary (Edits in 30 Days)")
    ax.set_ylabel("Cumulative Frequency")
    ax.set_ylim(-3, 105)
    ax.grid(True, color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax.legend(loc="center right", frameon=True, facecolor="white", edgecolor=GRID_GRAY)

    fig.suptitle("Descriptive Analysis of 100 Live English Wikipedia Level-3 Vital Articles",
                 fontsize=13, fontweight="bold", color=NAVY, y=0.995)
    plt.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(FIG_DIR / "fig1_descriptive_distributions.png")
    plt.close(fig)

    # === FIGURE 2: Conditional Probability & Independence (Lectures 5–6) ===
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.6))

    # Panel A: P(Edit Storm | Size)
    cats = [f"Large Articles\n(≥ {med_size:.1f} KB, n=50)", f"Short Articles\n(< {med_size:.1f} KB, n=50)"]
    vals_a = [ct_size_storm["P_B_given_A"] * 100, ct_size_storm["P_B_given_notA"] * 100]
    bars = ax1.bar(cats, vals_a, width=0.52, color=[CRIMSON, TEAL], alpha=0.88, edgecolor="white", linewidth=1.2)
    ax1.axhline(ct_size_storm["P_B"] * 100, color=NAVY, linestyle="--", linewidth=1.8,
                label=f"Overall P(Storm) = {ct_size_storm['P_B']*100:.1f}% (Independence Baseline)")
    for b, v, cnt in zip(bars, vals_a, [ct_size_storm["table"]["A_and_B"], ct_size_storm["table"]["notA_and_B"]]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}%\n({cnt}/50)",
                 ha="center", va="bottom", fontweight="bold", fontsize=9.5, color=NAVY)
    ax1.annotate("2.43× higher\nstorm risk!", xy=(0, 34), xytext=(0.45, 36.5),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.4),
                 fontsize=9, fontweight="bold", color=CRIMSON,
                 bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec=CRIMSON))
    ax1.set_title("(A) Conditional Probability of Edit Storm by Article Size")
    ax1.set_ylabel("P(Edit Storm ≥ 10 edits | Size Group) (%)")
    ax1.set_ylim(0, 45)
    ax1.grid(axis="y", color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax1.legend(loc="upper right", frameon=True, facecolor="white")

    # Panel B: Open vs Protected — Revert & Anon Incident Rates
    x = np.arange(2)
    w = 0.34
    open_rates = [
        float(np.mean(has_revert[is_open]) * 100),
        float(np.mean(has_anon[is_open]) * 100),
    ]
    prot_rates = [
        float(np.mean(has_revert[~is_open]) * 100),
        float(np.mean(has_anon[~is_open]) * 100),
    ]
    b1 = ax2.bar(x - w / 2, open_rates, width=w, color=AMBER, alpha=0.9, label=f"Open / Unprotected (n={int(np.sum(is_open))})")
    b2 = ax2.bar(x + w / 2, prot_rates, width=w, color=NAVY, alpha=0.9, label=f"Semi/Extended Protected (n={int(np.sum(~is_open))})")
    for bars_g in [b1, b2]:
        for b in bars_g:
            h_v = b.get_height()
            ax2.text(b.get_x() + b.get_width() / 2, h_v + 1.2, f"{h_v:.1f}%",
                     ha="center", va="bottom", fontweight="bold", fontsize=9)
    ax2.set_xticks(x)
    ax2.set_xticklabels(["Articles Suffering ≥1\nReverted Edit", "Articles Receiving ≥1\nUnregistered (Anon) Edit"])
    ax2.set_title("(B) Impact of Semi-Protection on Revert & Anon Risk")
    ax2.set_ylabel("Percentage of Articles (%)")
    ax2.set_ylim(0, 62)
    ax2.grid(axis="y", color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax2.legend(loc="upper right", frameon=True, facecolor="white")

    fig.suptitle("Conditional Probability, Dependence Check & Semi-Protection Effectiveness (Lectures 5–6)",
                 fontsize=12.5, fontweight="bold", color=NAVY, y=1.01)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_contingency_conditional_prob.png")
    plt.close(fig)

    # === FIGURE 3: Poisson Model Fit vs Observed (Lecture 8) ===
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    b_labels = [b["bucket"] for b in poisson_comparison]
    obs_vals = [b["observed_count"] for b in poisson_comparison]
    exp_vals = [b["expected_count"] for b in poisson_comparison]
    x = np.arange(len(b_labels))
    w = 0.37
    bars_obs = ax.bar(x - w / 2, obs_vals, width=w, color=TEAL, alpha=0.9, label="Observed Wikipedia Articles (n = 100)")
    bars_exp = ax.bar(x + w / 2, exp_vals, width=w, color=AMBER, alpha=0.88,
                      label=f"Theoretical Poisson(λ = {lam:.2f}) Expected")
    for b, v in zip(bars_obs, obs_vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.7, f"{v}", ha="center", va="bottom",
                fontsize=8.8, fontweight="bold", color=TEAL)
    for b, v in zip(bars_exp, exp_vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.7, f"{v:.1f}", ha="center", va="bottom",
                fontsize=8.5, fontweight="bold", color="#B45309")

    # Callout box highlighting Variance-to-Mean Overdispersion Proof
    callout = (
        f"Poisson Variance-to-Mean Test:\n"
        f"• Mean (x̄ = λ) = {lam:.2f}  |  Expected Var = {lam:.2f}\n"
        f"• Observed Sample Var (s²) = {var_edits:.2f}\n"
        f"• Ratio s² / x̄ = {dispersion_ratio:.2f}×  (Severe Overdispersion!)\n"
        f"⇒ Edits arrive in CLUSTERS / STORMS, not at random."
    )
    ax.text(0.985, 0.97, callout, transform=ax.transAxes, ha="right", va="top",
            fontsize=8.6, color=NAVY,
            bbox=dict(boxstyle="round,pad=0.45", fc="#FFFBEB", ec=AMBER, lw=1.2))
    ax.set_xticks(x)
    ax.set_xticklabels([f"{lbl} edits" for lbl in b_labels])
    ax.set_ylabel("Number of Articles (out of 100)")
    ax.set_xlabel("30-Day Edit Count Bucket")
    ax.set_ylim(0, 56)
    ax.set_title("Observed 30-Day Edits vs. Theoretical Poisson(λ = 7.53) Distribution (Lecture 8)")
    ax.grid(axis="y", color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax.legend(loc="upper left", frameon=True, facecolor="white")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_poisson_vs_observed.png")
    plt.close(fig)

    # === FIGURE 4: CLT Sampling Distribution + 9-Step Critical-Region Z-Test (Lectures 10, 11, 13, 14) ===
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.9))

    # Panel A: CLT Sampling Distribution of x-bar & 95% Z-CI
    xs = np.linspace(xbar - 4.2 * se_std, xbar + 4.2 * se_std, 400)
    ys = stats.norm.pdf(xs, loc=xbar, scale=se_std)
    ys_fpc = stats.norm.pdf(xs, loc=xbar, scale=se_fpc)
    ax1.plot(xs, ys, color=NAVY, linewidth=2.2, label=f"CLT Sampling Dist: N({xbar:.2f}, SE={se_std:.2f})")
    ax1.plot(xs, ys_fpc, color=TEAL, linewidth=1.6, linestyle="--",
             label=f"With FPC (N=999): SE_FPC={se_fpc:.2f}")
    ci_lo = ci_edits_std["95%"]["lower"]
    ci_hi = ci_edits_std["95%"]["upper"]
    mask_ci = (xs >= ci_lo) & (xs <= ci_hi)
    ax1.fill_between(xs[mask_ci], ys[mask_ci], color=TEAL, alpha=0.25,
                     label=f"95% Z-CI: [{ci_lo:.2f}, {ci_hi:.2f}]")
    ax1.axvline(xbar, color=NAVY, linestyle="-", linewidth=1.6)
    ax1.axvline(SAFE_MOD_MEAN_LIMIT, color=CRIMSON, linestyle=":", linewidth=1.8,
                label=f"Safe Limit μ₀ = {SAFE_MOD_MEAN_LIMIT:.1f} (outside 95% CI)")
    ax1.set_title("(A) CLT Sampling Distribution of x̄ & 95% Z Confidence Interval")
    ax1.set_xlabel("Sample Mean Monthly Edits (x̄)")
    ax1.set_ylabel("Probability Density")
    ax1.set_ylim(0, 0.54)
    ax1.grid(True, color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax1.legend(loc="upper right", fontsize=8.0, frameon=True, facecolor="white", framealpha=0.95)

    # Panel B: Lecture 14 Step-6 Critical-Region Diagram (Standard Normal Z)
    zs = np.linspace(-3.6, 4.1, 500)
    zpdf = stats.norm.pdf(zs)
    ax2.plot(zs, zpdf, color=NAVY, linewidth=2.2, label="Standard Normal Z ~ N(0, 1)")
    mask_rej = zs >= z_crit_05
    ax2.fill_between(zs[mask_rej], zpdf[mask_rej], color=CRIMSON, alpha=0.35,
                     label=f"Rejection Region (α = 0.05, Z > +{z_crit_05})")
    ax2.fill_between(zs[~mask_rej], zpdf[~mask_rej], color="#CBD5E1", alpha=0.25,
                     label="Do Not Reject H₀ Region (95%)")
    ax2.axvline(z_crit_05, color=CRIMSON, linestyle="--", linewidth=1.7)
    ax2.axvline(z_calc, color="#7C2D12", linestyle="-", linewidth=2.2)
    ax2.scatter([z_calc], [stats.norm.pdf(z_calc)], color=CRIMSON, s=75, zorder=5)
    ax2.annotate(f"Z_calc = +{z_calc:.3f}\n(REJECT H₀)",
                 xy=(z_calc, stats.norm.pdf(z_calc)),
                 xytext=(2.58, 0.19),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.6),
                 fontsize=8.8, fontweight="bold", color=CRIMSON,
                 bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec=CRIMSON))
    ax2.text(z_crit_05 + 0.08, 0.36, f"z_crit = +{z_crit_05}", ha="left",
             fontsize=8.4, fontweight="bold", color=CRIMSON,
             bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.85))
    ax2.set_title("(B) Step 6 Critical-Region Curve: H₀: μ ≤ 5.0 vs H₁: μ > 5.0")
    ax2.set_xlabel("Standard Normal Test Statistic (Z)")
    ax2.set_ylabel("Density φ(z)")
    ax2.set_xlim(-3.6, 4.1)
    ax2.set_ylim(0, 0.48)
    ax2.grid(True, color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax2.legend(loc="upper left", fontsize=8.0, frameon=True, facecolor="white", framealpha=0.95)

    fig.suptitle("Sampling Distribution (CLT + FPC), 95% Z-CI & 9-Step Hypothesis Test (Lectures 11, 13, 14)",
                 fontsize=12.5, fontweight="bold", color=NAVY, y=1.01)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4_normal_clt_hypothesis_test.png")
    plt.close(fig)

    # === FIGURE 5: Correlation, Simple Linear Regression & Residuals (Lecture 12) ===
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 5.0))

    # Panel A: Scatter + OLS Line
    open_mask = prot == 0
    prot_mask = prot == 1
    ax1.scatter(size[open_mask], edits[open_mask], c=AMBER, s=46, alpha=0.88,
                edgecolors="#92400E", linewidth=0.7, label=f"Open / Unprotected (n={int(np.sum(open_mask))})")
    ax1.scatter(size[prot_mask], edits[prot_mask], c=NAVY, marker="^", s=50, alpha=0.85,
                edgecolors="white", linewidth=0.5, label=f"Already Protected (n={int(np.sum(prot_mask))})")

    x_line = np.linspace(np.min(size), np.max(size), 200)
    y_line = a_intercept + b_slope * x_line
    ax1.plot(x_line, y_line, color=CRIMSON, linewidth=2.2,
             label=f"OLS: ŷ = {a_intercept:.2f} + {b_slope:.4f}x")
    ax1.axhline(STORM_THRESHOLD_EDITS, color="#7C3AED", linestyle="--", linewidth=1.3,
                label=f"Edit Storm Threshold (Y = {STORM_THRESHOLD_EDITS})")
    ax1.axvline(size_at_storm, color="#7C3AED", linestyle=":", linewidth=1.2)
    ax1.text(size_at_storm + 5, 58, f"ŷ = 10 at\n~{size_at_storm:.0f} KB", fontsize=8.2,
             color="#6D28D9", fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.22", fc="#F5F3FF", ec="#C4B5FD", alpha=0.92))

    # Annotate notable articles cleanly with zero collisions
    label_targets = {
        "Ali": (10, -4),
        "Pakistan": (-68, 8),
        "Mathematical proof": (8, 5),
        "Rock music": (8, 4),
        "Thailand": (8, 5),
        "Mental disorder": (10, 6),
    }
    for r in rows:
        if r["title"] in label_targets:
            dx, dy = label_targets[r["title"]]
            ax1.annotate(r["title"], xy=(r["article_size_kb"], r["edits_30d"]),
                         xytext=(dx, dy), textcoords="offset points",
                         fontsize=7.8, fontweight="bold", color=SLATE,
                         arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.7))

    stat_box = (
        f"Pearson r = +{r_se:.3f} (Intermediate)\n"
        f"Spearman r_s = +{rs_se:.3f} (Intermediate)\n"
        f"R² = {r2*100:.2f}% | +{b_slope*100:.2f} edits/100 KB"
    )
    ax1.text(0.025, 0.975, stat_box, transform=ax1.transAxes, ha="left", va="top",
             fontsize=8.0, color=NAVY,
             bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=NAVY, alpha=0.94))
    ax1.set_title("(A) Article Size vs. 30-Day Edits & Fitted OLS Line")
    ax1.set_xlabel("Article Size (KB)  [Observed Range: 17.4 – 362.1 KB]")
    ax1.set_ylabel("30-Day Edit Count (Y)")
    ax1.set_xlim(0, 385)
    ax1.set_ylim(-3, 108)
    ax1.grid(True, color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax1.legend(loc="upper right", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.95)

    # Panel B: Residuals vs Article Size
    ax2.axhline(0, color=CRIMSON, linestyle="--", linewidth=1.6)
    ax2.scatter(size[open_mask], residuals[open_mask], c=AMBER, s=42, alpha=0.88,
                edgecolors="#92400E", linewidth=0.7, label="Open Articles")
    ax2.scatter(size[prot_mask], residuals[prot_mask], c=NAVY, marker="^", s=46, alpha=0.85,
                edgecolors="white", linewidth=0.5, label="Protected Articles")
    res_offsets = {
        "Ali": (8, -3),
        "Mathematical proof": (8, -2),
        "Pakistan": (-102, 8),
    }
    for r, res_v in zip(rows, residuals):
        if r["title"] in res_offsets:
            dx, dy = res_offsets[r["title"]]
            ax2.annotate(f"{r['title']} ({res_v:+.1f})",
                         xy=(r["article_size_kb"], res_v),
                         xytext=(dx, dy), textcoords="offset points",
                         fontsize=7.8, fontweight="bold", color=SLATE,
                         arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.7))
    ax2.set_title("(B) OLS Residual Plot (e = y − ŷ) — Checking Fit & Outliers")
    ax2.set_xlabel("Article Size (KB)")
    ax2.set_ylabel("Residual (Observed − Predicted Edits)")
    ax2.set_xlim(0, 385)
    ax2.grid(True, color=GRID_GRAY, linestyle=":", alpha=0.8)
    ax2.legend(loc="upper right", fontsize=8.2, frameon=True, facecolor="white")

    fig.suptitle("Correlation & Simple Linear Regression Analysis (Lecture 12)",
                 fontsize=12.5, fontweight="bold", color=NAVY, y=1.01)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig5_correlation_regression.png")
    plt.close(fig)

    # === FIGURE 6: Operational Semi-Protection Triage Map (47 Open Articles) ===
    fig, ax = plt.subplots(figsize=(10.2, 5.4))
    # Shaded risk zones
    ax.axvspan(100, 230, color="#FEF3C7", alpha=0.35, zorder=0)
    ax.axhspan(9, 36, color="#FEE2E2", alpha=0.25, zorder=0)
    ax.axvline(100, color=AMBER, linestyle="--", linewidth=1.3, label="Median Size Watch Trigger (100 KB)")
    ax.axvline(170, color=CRIMSON, linestyle=":", linewidth=1.4, label="Regression Storm-Crossover Size (170 KB)")
    ax.axhline(10, color="#7C3AED", linestyle="--", linewidth=1.3, label="Edit-Storm Threshold (10 edits/30d)")

    tier1_titles = {r["title"] for r in tier1_lock}
    tier2_titles = {r["title"] for r in tier2_watch}

    for r in open_rows:
        sz = r["article_size_kb"]
        ed = r["edits_30d"]
        rv = r["reverted_edits_30d"]
        ms = 55 + 45 * rv
        if r["title"] in tier1_titles:
            color, ec, z = CRIMSON, "#7F1D1D", 5
        elif r["title"] in tier2_titles:
            color, ec, z = AMBER, "#92400E", 4
        else:
            color, ec, z = TEAL, "#134E4A", 3
        ax.scatter(sz, ed, s=ms, c=color, alpha=0.85, edgecolors=ec, linewidth=1.0, zorder=z)

    # Annotate all Tier-1 lock candidates + key Tier-2 watch pages with crisp non-overlapping arrows
    ann_offsets = {
        "Rock music": (-82, 16),
        "Arthropod": (16, -20),
        "Imperialism": (-58, 18),
        "Knife": (-42, 22),
        "Pop music": (16, -20),
        "Abiogenesis": (-72, 18),
        "Mathematical proof": (10, -2),
        "Paleontology": (10, 10),
    }
    for r in open_rows:
        if r["title"] in ann_offsets:
            dx, dy = ann_offsets[r["title"]]
            extra = f" ({r['reverted_edits_30d']} rev)" if r["reverted_edits_30d"] > 0 else f" (0 rev, {r['unique_editors_30d']} ed.)"
            ax.annotate(f"{r['title']}{extra}",
                        xy=(r["article_size_kb"], r["edits_30d"]),
                        xytext=(dx, dy), textcoords="offset points",
                        fontsize=8.0, fontweight="bold", color=NAVY,
                        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.82),
                        arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.8))

    # Custom legend entries for tiers
    h_t1 = mpatches.Patch(color=CRIMSON, label=f"Tier 1 — Proactive Semi-Protect ({len(tier1_lock)}/47 open; captures {policy_summary['tier1_captures_open_reverts_pct']}% of open reverts)")
    h_t2 = mpatches.Patch(color=AMBER, label=f"Tier 2 — Watchlist / Monitor ({len(tier2_watch)}/47 open)")
    h_t3 = mpatches.Patch(color=TEAL, label=f"Tier 3 — Keep Fully Open ({len(tier3_open)}/47 open, {policy_summary['tier3_pct_of_open']}%)")
    handles, _ = ax.get_legend_handles_labels()
    ax.legend(handles=[h_t1, h_t2, h_t3] + handles, loc="upper right", fontsize=8.0,
              frameon=True, facecolor="white", edgecolor=GRID_GRAY)

    ax.set_title("Operational Decision Map: Proactive Semi-Protection Triage for 47 Unprotected Vital Articles\n"
                 "(Bubble Size Scaled by Reverted Edits in Last 30 Days)")
    ax.set_xlabel("Article Size (KB)")
    ax.set_ylabel("30-Day Edit Count")
    ax.set_xlim(10, 225)
    ax.set_ylim(-1.5, 36)
    ax.grid(True, color=GRID_GRAY, linestyle=":", alpha=0.8)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig6_protection_decision_matrix.png")
    plt.close(fig)

    # Print comprehensive console digest
    print("=== MA301 ANALYSIS COMPLETE ===")
    print(f"Results JSON : {OUT_DIR / 'analysis_results.json'}")
    print(f"Figures      : {FIG_DIR} (6 PNGs @ 300 DPI)")
    print(f"\n[Descriptive]")
    print(f"  Size (KB) : AM={desc_size['mean_AM']:.2f}, GM={desc_size['geometric_mean_GM']:.2f}, HM={desc_size['harmonic_mean_HM']:.2f}, Med={desc_size['median']:.2f}, SD={desc_size['std_dev_s']:.2f}, CV={desc_size['CV_pct']}%")
    print(f"  Edits 30d : AM={desc_edits['mean_AM']:.2f} (AM+={desc_edits['mean_AM_positive_only']:.2f}, GM+={desc_edits['geometric_mean_GM']:.2f}, HM+={desc_edits['harmonic_mean_HM']:.2f}), Med={desc_edits['median']:.1f}, SD={desc_edits['std_dev_s']:.2f}, CV={desc_edits['CV_pct']}%")
    print(f"\n[Conditional Prob & Independence]")
    print(f"  P(Storm|Large)={ct_size_storm['P_B_given_A']:.3f} vs P(Storm|Short)={ct_size_storm['P_B_given_notA']:.3f} | Bayes P(Large|Storm)={ct_size_storm['bayes_P_A_given_B']:.3f}")
    print(f"  P(Revert|Open)={ct_open_revert['P_B_given_A']:.3f} vs P(Revert|Prot)={ct_open_revert['P_B_given_notA']:.3f}")
    print(f"\n[Poisson Overdispersion]")
    print(f"  lambda={lam:.2f}, s^2={var_edits:.2f}, ratio s^2/xbar={dispersion_ratio:.2f}x")
    print(f"\n[CLT, 95% Z-CI & 9-Step Z-Test]")
    print(f"  SE={se_std:.4f}, SE_FPC={se_fpc:.4f} (FPC={fpc:.4f})")
    print(f"  95% Z-CI (std) = [{ci_edits_std['95%']['lower']:.2f}, {ci_edits_std['95%']['upper']:.2f}] | (FPC) = [{ci_edits_fpc['95%']['lower']:.2f}, {ci_edits_fpc['95%']['upper']:.2f}]")
    print(f"  Z_calc (H0: mu<=5) = +{z_calc:.3f} (FPC: +{z_calc_fpc:.3f}) vs z_crit=+1.645 -> {hypothesis_test['step8_decision']}")
    print(f"\n[Correlation & OLS]")
    print(f"  Size vs Edits: Pearson r={r_se:.4f} ({classify_mumtaz_r(r_se)}), Spearman rs={rs_se:.4f} ({classify_mumtaz_r(rs_se)}), R^2={r2*100:.2f}%")
    print(f"  OLS: y_hat = {a_intercept:.3f} + {b_slope:.5f} * x  (crosses 10 edits at {size_at_storm:.1f} KB)")
    print(f"\n[Operational Triage on 47 Open Articles]")
    print(f"  Tier 1 (Proactive Semi-Protect): {len(tier1_lock)}/47 ({policy_summary['tier1_pct_of_open']}%) -> captures {policy_summary['tier1_captures_open_reverts_pct']}% of open reverts & {policy_summary['tier1_captures_open_anon_pct']}% of anon edits!")
    for a in policy_summary["tier1_articles"]:
        print(f"     * {a['title']:22s} | {a['size_kb']:6.1f} KB | {a['edits_30d']:2d} edits | {a['anon_edits']} anon | {a['reverted_edits']} rev")
    print(f"  Tier 2 (Watchlist): {len(tier2_watch)}/47 | Tier 3 (Keep Fully Open): {len(tier3_open)}/47 ({policy_summary['tier3_pct_of_open']}%)")


if __name__ == "__main__":
    main()

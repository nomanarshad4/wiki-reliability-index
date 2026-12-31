# WikiGuard — Wiki Reliability Index

**WikiGuard** is a live Wikipedia article reliability & protection analyzer powered by a statistical study of **100 English Wikipedia Level-3 Vital Articles** (*"When Should Wikipedia Lock an Article? A Statistical Study of Article Size and Edit Storms"*). It combines real-time MediaWiki API inspection with a 3-tier protection policy to identify edit storms, reverted edits, and unregistered-editor risk without over-locking benign pages.

Built for **MA301 — Probability & Statistics** (Section F25-CS-A, Fall 2026, NASTP Institute of Information Technology), supervised by Dr. Muhammad Mumtaz.

**Live Web App:** https://wikiguard-ma301.vercel.app

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6-F7DF1E?logo=javascript&logoColor=black)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![MediaWiki API](https://img.shields.io/badge/MediaWiki-Action%20%26%20REST%20API-006699?logo=wikipedia&logoColor=white)
![Vercel](https://img.shields.io/badge/Deployed%20on-Vercel-000000?logo=vercel&logoColor=white)

![WikiGuard Live Article Check Interface](Documents/assets/wikiguard_live_app_showcase.png)

![WikiGuard Article Reliability & Source Trust Popup](Documents/assets/wikiguard_popup_preview.png)

---

## Features

- **Live Wikipedia Article Scanner:** Searches any English Wikipedia article in real time via the public MediaWiki Action API and Wikimedia REST Feed API (Trending Now, Homepage Featured, In the News, Edited Right Now, and Open Only).
- **Manipulation Risk & Source Trust Inspector:** Evaluates recent revision history, undone/reverted edits, anonymous (unregistered) edit activity, and external reference domains (`TRUSTED` vs. `CAUTION` sources).
- **3-Tier Protection Policy Engine:**
  - **Tier 1 (Lock Now):** Proactively semi-protecting just **6 of 47 open articles (12.8%)** captures **42.2% of open-page reverted edits** and **33.3% of unregistered edits**.
  - **Keeps 87.2% of open pages unlocked**, avoiding false-positive locks on benign single-editor cleanups.
- **Reproducible Statistical Pipeline (MA301 Lectures 1–14):** Full data collection, grouped frequency tables, Poisson overdispersion testing, CLT & 95% Z-confidence intervals, 9-step Z-hypothesis testing, and OLS regression, plus automated DOCX/PDF report and PPTX deck generation.
- **Neo-Brutalist Editorial UI:** High-contrast Orange (`#FF6B2B`), Camel Sand (`#F7E9D7`), Pure White (`#FFFFFF`), Ink Black (`#111111`), and Accent Gold (`#FFD000`) theme with responsive cards and interactive popups.

---

## Technology Stack

- **Frontend:** HTML5, CSS3 (Neo-Brutalist Orange / Camel / White design system), Vanilla JavaScript (ES6)
- **APIs & Data Sources:** Wikipedia MediaWiki Action API (`en.wikipedia.org/w/api.php`), Wikimedia REST Feed API (`rest_v1/feed/featured`)
- **Statistical Analysis & Visualization:** Python 3.10+, `numpy`, `scipy`, `matplotlib`, `requests`
- **Document & Presentation Automation:** `python-docx`, `python-pptx`
- **Hosting & Deployment:** Vercel (static frontend)

---

## Tags / Topics

`wikipedia` · `mediawiki-api` · `reliability-index` · `probability-and-statistics` · `data-analysis` · `edit-storms` · `vanilla-javascript` · `python` · `scipy` · `matplotlib` · `vercel`

---

## Quick Start

### 1. Run the Web App Locally

Open `web/index.html` with any static server (no build step or API keys required):

```powershell
# Using Python's built-in HTTP server
python -m http.server 8080 --directory web
```

Then visit `http://127.0.0.1:8080` in your browser, or use the live deployment at https://wikiguard-ma301.vercel.app.

### 2. Reproduce Statistical Tables, Figures & Deliverables

Requires **Python 3.10+** with `requests`, `numpy`, `scipy`, `matplotlib`, `python-docx`, and `python-pptx`.

```powershell
# 1. Re-run all MA301 statistical calculations & regenerate all 6 figures from the saved dataset
python src/analyze_wikipedia_ccp.py

# 2. Rebuild the 6-page DOCX + PDF report
python src/build_report.py

# 3. Rebuild the Atelier-themed charts & presentation deck
python src/render_hero_artwork.py
python src/render_atelier_charts.py
python src/build_presentation.py

# (Optional) Re-fetch live data directly from the Wikipedia MediaWiki Action API:
# Revision counts inside the fixed UTC window (2026-11-26 to 2026-12-26) are invariant,
# while current article byte-lengths and protection levels reflect live Wikipedia state.
python src/collect_wikipedia_data.py
```

---

## Key Headline Findings (MA301 Lectures 1–14)

- **Sampling Frame:** Simple random sample without replacement of **$n = 100$** articles (`seed=42`) from English Wikipedia's **$N = 999$** Level-3 Vital Articles ($n/N = 10.01\% > 5\% \implies$ Finite Population Correction $FPC = 0.9491$).
- **Descriptive Statistics (Lec 1–3):** 30-day edits are heavily right-skewed ($\bar{x} = 7.53$, Median $= 5.0$, $Q_3 = 9.0$, $s = 10.51$, $CV = 139.63\%$ vs. $64.20\%$ for size). $AM \ge GM \ge HM$ holds strictly on every variable.
- **Conditional Probability & Bayes (Lec 5–6):** $P(\text{Storm} \mid \text{Large}) = 34.0\%$ vs. $P(\text{Storm} \mid \text{Short}) = 14.0\%$ ($2.43\times$ risk); $P(L \cap S) = 0.170 \neq P(L)P(S) = 0.120$ (Not Independent); Bayes $P(\text{Large} \mid \text{Storm}) = 70.83\%$. Semi-protection cuts revert incidence from $48.9\%$ (Open) to $28.3\%$ (Protected) and unregistered edits from $44.7\%$ to $0.0\%$.
- **Poisson Fit & Overdispersion (Lec 8):** $s^2 / \bar{x} = 110.55 / 7.53 = 14.68\times \gg 1$, mathematically proving edits arrive in bursty clusters rather than at a uniform random Poisson rate.
- **CLT, 95% Z-CI & 9-Step Hypothesis Test (Lec 10, 11, 13, 14):** 95% Z-CI $= [5.47, 9.59]$ edits/30d (FPC: $[5.57, 9.49]$). Testing $H_0: \mu \le 5.0$ vs. $H_1: \mu > 5.0$ ($\alpha = 0.05$, $z_{\text{crit}} = +1.645$) gives $Z_{\text{calc}} = +2.406$ (FPC: $+2.535$) $\implies$ **REJECT $H_0$**.
- **Correlation & Simple Linear Regression (Lec 12):** Pearson $r = +0.360$ (Intermediate), Spearman $r_s = +0.460$ (Intermediate), OLS $\hat{y} = 1.637 + 0.04950x$ ($R^2 = 12.95\%$, $+4.95$ edits per $+100$ KB; crosses 10 edits/30d at $169.0$ KB).

---

## Project Structure

```text
wikimedia_ccp/
├── .gitignore                            # Ignores .env, secrets, .vercel, Python caches, OS files
├── README.md                             # Project documentation, visuals, findings & setup
├── data/
│   ├── wikipedia_vital100_raw.csv        # 100 live English Wikipedia Level-3 Vital Articles (seed=42)
│   └── collection_metadata.json          # MediaWiki API parameters, N=999, UTC window, seed
├── Documents/
│   ├── Report.pdf                        # 6-page statistical CCP report
│   ├── MA301_CCP_WikiGuard_Final_Presentation.pptx
│   ├── assets/                           # App showcase PNGs, case visuals, hero artwork
│   └── charts/                           # Single-panel light & dark presentation charts
├── figures/
│   ├── fig1_descriptive_distributions.png
│   ├── fig2_contingency_conditional_prob.png
│   ├── fig3_poisson_vs_observed.png
│   ├── fig4_normal_clt_hypothesis_test.png
│   ├── fig5_correlation_regression.png
│   └── fig6_protection_decision_matrix.png
├── outputs/
│   ├── analysis_results.json             # Structured numeric outputs for every test & table
│   ├── freq_table_size_kb.csv            # Sturges' Rule (k=8) grouped table — Article Size
│   ├── freq_table_edits_30d.csv          # Sturges' Rule (k=8) grouped table — 30-Day Edits
│   └── poisson_fit_table.csv             # Observed vs. Poisson(lambda=7.53) expected counts
├── src/
│   ├── collect_wikipedia_data.py         # Live MediaWiki Action API collector
│   ├── analyze_wikipedia_ccp.py          # Full MA301 statistical analysis & 6 figures
│   ├── build_report.py                   # Generates 6-page CCP report
│   ├── render_hero_artwork.py            # Generates hero & cloud artwork
│   ├── render_atelier_charts.py          # Renders single-panel slide charts
│   ├── render_case_visuals.py            # Renders case study cards
│   ├── render_ppt_synced_visuals.py      # Renders synced hoax cards & WikiGuard previews
│   ├── render_xotoe_theme_assets.py      # Renders theme assets
│   └── build_presentation.py             # Generates final PPTX deck
└── web/
    ├── index.html                        # WikiGuard live web app
    ├── styles.css                        # Neo-Brutalist Orange / Camel / White theme
    ├── app.js                            # Live MediaWiki API search, feeds & MA301 engine
    └── data/vital100.js                  # Embedded 100-article dataset for offline/local use
```

# Child Mortality & Access to Care — SDG 3.2.1 Analysis (2000–2024)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-3.1-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-7.2-3F4F75?logo=plotly&logoColor=white)
![statsmodels](https://img.shields.io/badge/statsmodels-0.15-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

End-to-end data pipeline that fetches World Bank and WHO data, projects every country's under-5 mortality rate to 2030, and tests whether healthcare access reduces child deaths independently of national income. Includes 10 decision-focused analyses: prioritization, impact sizing, bootstrap forecasting, shift-share decomposition and regression with controls.

**[Live dashboard](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/)**

---

## The question

> SDG Target 3.2.1 calls for all countries to reduce under-5 mortality to at most 25 per 1,000 live births by 2030. **Is the world on track — and does access to healthcare matter beyond what national wealth already explains?**

---

## Key findings

### 1. Global under-5 mortality fell 51 % — but the 2030 target is still out of reach

The world rate dropped from **76.7** (2000) to **37.4** (2024). At the current pace, the global average will not reach 25 per 1,000 by 2030.

![World trend](outputs/charts/01_hook_world_trend.png)

### 2. 61 countries are off track — and they hold 76 % of all child deaths

Of 196 countries assessed, 61 are projected to miss the SDG target. These off-track nations account for **75.8 %** of the world's under-5 deaths.

![On-track status](outputs/charts/04_on_track_status.png)

### 3. Sub-Saharan Africa's share of child deaths has grown from 41 % to 60 %

Every region reduced mortality in absolute terms, but Sub-Saharan Africa's progress was slower, causing its share of the global burden to rise.

![Deaths share by region](outputs/charts/03_deaths_share_by_region.png)

### 4. Healthcare access predicts child survival — even after controlling for income

UHC service coverage and log(U5MR) correlate at **r = −0.826**. Controlling for log GDP per capita, the partial correlation is still **r = −0.355** (n = 192, p < 0.001). An OLS regression yields **R² = 0.778**, confirming that health system coverage is a statistically significant predictor of child mortality beyond national income alone.

![Access vs mortality](outputs/charts/05_access_vs_mortality.png)

### 5. Boys face persistently higher biological risk

Male U5MR (39.7) exceeds female (34.9) by **4.8 per 1,000** in the latest year — a gap driven by neonatal biological vulnerability, not differential access.

---

## 10 Decision Stories

| # | Decision question | Key finding | Method | Links |
|---|---|---|---|---|
| 1 | If ISS can fund kiosks in only 5 countries, which 5? | Niger, Nigeria, Congo DR, Chad, India rank top 5 under 3+ weighting schemes | Composite score (burden 50%, access gap 30%, trajectory 20%), min-max normalised, 4 robustness checks | [story](stories/01_prioritization/story.md) · [article](stories/01_prioritization/article.md) |
| 2 | How many deaths avoidable 2025–2030? | **1.2M–12.2M** avoidable (realistic p75-ARR to upper bound); top 10 hold 75% | Two scenarios: upper bound (all at 25) + realistic (p75 ARR = 3.5%/yr) | [story](stories/02_impact_sizing/story.md) · [article](stories/02_impact_sizing/article.md) |
| 3 | Which countries beat expectations given income? | Income explains 75% of U5MR variation (R²=0.75); over-performers have higher UHC and physician density | OLS log U5MR ~ log GDP pc, residual ranking | [story](stories/03_positive_deviance/story.md) · [article](stories/03_positive_deviance/article.md) |
| 4 | Which countries risk missing 25/1,000 by 2030? | **53** countries >90% probability of missing; 130 already achieved; 5 at risk | Rolling 5-yr ARR Monte Carlo, 2,000 draws per country | [story](stories/04_forecast_risk/story.md) · [article](stories/04_forecast_risk/article.md) |
| 5 | Why did SSA's death share rise? | Slower decline (+9.5 pp), birth growth (+35.6 pp), interaction (−25.4 pp) sum to +19.7 pp | Shift-share decomposition with interaction term | [story](stories/05_root_cause/story.md) · [article](stories/05_root_cause/article.md) |
| 6 | Should kiosks focus on newborns or older children? | Neonatal share rose from **48.6% to 53.1%**; first 28 days now the dominant risk window | NMR/U5MR ratio by region and income group, 2000 vs 2024 | [story](stories/06_targeting/story.md) · [article](stories/06_targeting/article.md) |
| 7 | Which services predict lower mortality after income control? | **UHC index** strongest predictor (coef=−0.365, p<0.001, n=192) | OLS with standardised coefficients, robust SEs, individual + combined models | [story](stories/07_access_matters/story.md) · [article](stories/07_access_matters/article.md) |
| 8 | Are high-mortality countries catching up? | Yes: beta convergence slope=0.49 (p=0.002), sigma narrowing at 0.0021/yr | Beta + sigma convergence tests | [story](stories/08_convergence/story.md) · [article](stories/08_convergence/article.md) |
| 9 | Where are girls dying at unexpectedly high rates? | 1 country with F/M ratio ≥1.0; **8 total flagged** for possible excess female mortality | F/M U5MR ratio vs biological expected range (0.83–0.91) | [story](stories/09_girls_vs_boys/story.md) · [article](stories/09_girls_vs_boys/article.md) |
| 10 | Did COVID disrupt vaccination, and has it recovered? | 119/193 countries saw DTP3 drop; only **47% recovered** by 2023; 31 off-track still below (countries only, aggregates excluded) | Balanced panel 2019/2021/2023, country metadata filter | [story](stories/10_vaccination_shock/story.md) · [article](stories/10_vaccination_shock/article.md) |

![Top 15 kiosk priority countries](stories/01_prioritization/prioritization.png)

![Avoidable deaths by country](stories/02_impact_sizing/impact_sizing.png)

![Rolling-ARR forecast risk](stories/04_forecast_risk/forecast_risk.png)

---

## Visual Gallery

Five interactive visualization stories exploring the data from different angles.

| # | Visualization | Key insight | Links |
|---|---|---|---|
| 11 | Animated choropleth map | 96% of 196 countries improved U5MR since 2000; median fell 31→15/1,000 | [story](stories/11_animated_map/story.md) · [live](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/11_animated_map.html) |
| 12 | Gapminder bubble chart | 63/188 countries still above 25/1,000 target in 2024 | [story](stories/12_gapminder/story.md) · [live](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/12_gapminder.html) |
| 13 | Progress dot plot | 96% improved but 61 remain off track | [story](stories/13_progress_dots/story.md) · [live](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/13_progress_dots.html) |
| 14 | Regional bump chart | Sub-Saharan Africa held rank 1 (highest mortality) throughout 2000–2024 | [story](stories/14_bump_chart/story.md) · [live](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/14_bump_chart.html) |
| 15 | Where children die (waffle) | SSA's share rose 41%→60% even as total deaths halved (10.1M→4.9M) | [story](stories/15_where_children_die/story.md) · [live](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/15_where_children_die.html) |

![Animated map (static)](stories/11_animated_map/animated_map.png)
![Gapminder snapshot](stories/12_gapminder/gapminder.png)
![Progress dots](stories/13_progress_dots/progress_dots.png)
![Bump chart](stories/14_bump_chart/bump_chart.png)
![Where children die](stories/15_where_children_die/where_children_die.png)

---

## Methods

| Item | Detail |
|------|--------|
| **Data sources** | World Bank WDI / UN IGME via World Bank API v2; WHO GHO API (UHC service coverage index) |
| **Indicators** | U5MR (total, male, female), under-5 deaths, UHC index, physicians per 1,000, health expenditure per capita, GDP per capita |
| **2030 projection** | Annual Rate of Reduction (ARR) from ~2015 to latest year, extrapolated to 2030 |
| **Correlation** | Pearson *r* (bivariate), partial *r* controlling for log GDP per capita |
| **Regression** | OLS: log(U5MR) ~ UHC + log(GDP pc) via statsmodels |

## Limitations

- **ARR extrapolation** assumes a constant rate of decline; real progress may accelerate or stall due to policy, conflict, pandemics, or economic shocks.
- **Data gaps** in fragile and conflict-affected states may understate the true burden.
- **Regional aggregates** use World Bank computed values where available; otherwise unweighted country-level means.
- **Physician density and health spending** data are sparse for many low-income countries.

---

## Project structure

```
iss-sdg3-child-mortality/
├── src/
│   ├── fetch.py          # Download raw data from World Bank & WHO APIs
│   ├── clean.py          # Build tidy long/wide tables
│   ├── analyze.py        # Projections, correlations, OLS regression
│   ├── charts.py         # 7 story-driven matplotlib charts (200 dpi)
│   ├── dashboard.py      # Self-contained Plotly HTML dashboard
│   ├── export.py         # Tableau CSV + Excel workbook
│   ├── summary.py        # Generate summary.md with key findings
│   ├── audience_qa.py    # Audience Q&A + focus-country chart
│   ├── story_common.py   # Shared helpers for decision stories
│   └── run_all.py        # Pipeline orchestrator (runs all steps + stories)
├── stories/
│   ├── 01_prioritization/  # 10 decision stories + 5 viz stories
│   ├── ...                 # Each with analysis.py, story.md, article.md,
│   └── 15_where_children_die/  # chart PNGs, and medium_cover.png
├── data/
│   ├── raw/              # API downloads (git-ignored, re-fetch with fetch.py)
│   └── clean/            # Processed CSVs
├── outputs/
│   ├── charts/           # 8 PNG charts
│   ├── dashboard.html    # Interactive Plotly dashboard
│   ├── summary.md        # Narrative summary
│   ├── sdg3_workbook.xlsx
│   └── tableau_export.csv
├── docs/
│   ├── index.html        # GitHub Pages (copy of dashboard)
│   └── viz/              # Interactive HTML visualizations (stories 11-15)
├── STORIES_PLAN.md
├── requirements.txt
├── LICENSE
└── README.md
```

## How to run

```bash
git clone https://github.com/Vardhini-sirla/iss-sdg3-child-mortality.git
cd iss-sdg3-child-mortality
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/run_all.py
```

The pipeline fetches fresh data from the APIs and regenerates all outputs end to end.

---

## Context

Completed as a **Data Analytics & Research Intern** at the **International Sibling Society** (Fall 2026).

---

*MIT License — Vardhini Sirla, 2026*

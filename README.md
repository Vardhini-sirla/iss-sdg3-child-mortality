# Child Mortality & Access to Care — SDG 3.2.1 Analysis (2000–2024)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-3.1-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-7.2-3F4F75?logo=plotly&logoColor=white)
![statsmodels](https://img.shields.io/badge/statsmodels-0.15-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

End-to-end data pipeline that fetches World Bank and WHO data, projects every country's under-5 mortality rate to 2030, and tests whether healthcare access reduces child deaths independently of national income.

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
│   └── run_all.py        # Pipeline orchestrator (runs all steps)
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
│   └── index.html        # GitHub Pages (copy of dashboard)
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

# SDG 3.2.1 Under-5 Mortality Analysis -- Summary

## Indicator
**SDG 3.2.1**: Under-5 mortality rate (deaths per 1,000 live births).
Target: all countries at or below **25 per 1,000** by 2030.

---

## Key findings

1. **Global decline**: The world under-5 mortality rate fell from 76.7 (2000) to 37.4 (2024), a **51% decline** -- substantial progress, but not fast enough to meet the 2030 target globally.

2. **Off-track countries dominate deaths**: Of 196 countries assessed, **61** are off track for the 2030 target. These countries account for **75.8%** of all under-5 deaths worldwide.

3. **Regional disparity**: Sub-Saharan Africa's share of global under-5 deaths has grown over time as other regions achieved faster mortality reductions. The region still carries the heaviest burden.

4. **Healthcare access matters -- even after controlling for income**: UHC service coverage and log(U5MR) show a Pearson correlation of **r = -0.826**. Controlling for log GDP per capita, the partial correlation is **r = -0.355** (n = 192). An OLS regression (log U5MR ~ UHC + log GDP pc) yields R-squared = 0.778, with UHC coefficient p = 4.67e-07 and GDP coefficient p = 2.94e-16. **Yes -- UHC coverage remains a statistically significant predictor of child mortality even after controlling for national income.**

5. **Health spending (secondary)**: Log health expenditure per capita also correlates with log(U5MR) at **r = -0.866**, but spending and national income are highly collinear, so this largely reflects GDP rather than independent policy effort.

6. **Top improvers**: Countries with the fastest recent declines include North Macedonia (-75%), South Sudan (-60%), Nauru (-53%). Targeted investment in maternal and child health drove many of these gains.

7. **Furthest from target**: The countries with the highest current U5MR include Nigeria (116), Niger (111), Somalia, Fed. Rep. (101). These nations face compounding challenges of poverty, conflict, and weak health infrastructure.

- **Sex gap**: Male U5MR (39.7) exceeds female (34.9) by 4.8 per 1,000 in the latest year, reflecting biological vulnerability.

---

## Methods

| Item | Detail |
|------|--------|
| Data source | World Bank WDI / UN IGME via World Bank API v2 |
| Time span | 2000--2024 (latest available year varies) |
| Indicators | U5MR (total, male, female), under-5 deaths, UHC index, physicians per 1,000, health expenditure per capita, GDP per capita |
| Projection | Annual Rate of Reduction (ARR) from ~2015 to latest, extrapolated to 2030 |
| UHC data | WHO GHO API (UHC_INDEX_REPORTED), latest value per country |
| Correlation | Pearson r (bivariate), partial r controlling for log GDP pc |
| Regression | OLS: log(U5MR) ~ UHC + log(GDP pc) via statsmodels |
| Tools | Python (pandas, matplotlib, plotly, scipy, statsmodels), Tableau export |

---

## Limitations

- **ARR extrapolation** assumes a constant rate of decline; real-world progress may accelerate or stall due to policy changes, conflict, pandemics, or economic shocks.
- **Data gaps**: Some fragile and conflict-affected states have incomplete or outdated data, which may understate the true burden.
- **Regional aggregates**: Where World Bank regional aggregates were unavailable, country-level means were used as a proxy -- these are unweighted and may differ from population-weighted aggregates.
- **Physician density and health spending** data are sparse for many low-income countries, limiting the access-vs-outcome analysis to countries with available data.

---

## Cycle 1 to Cycle 2 improvements

| Dimension | Cycle 1 (SDG 8.6.1 NEET) | Cycle 2 (SDG 3.2.1 Under-5 Mortality) |
|-----------|---------------------------|---------------------------------------|
| Indicators | 3 (NEET total, male, female) + population | 8 (mortality, deaths, UHC, physicians, spending, GDP) |
| Analytical depth | Trend + gender gap + outlier detection | 2030 projections, access-outcome correlation, regional death share shifts, sex gap |
| Chart storytelling | Descriptive titles | Finding-first titles that lead with the insight |
| Chart count | 6 matplotlib PNGs | 7 story-driven matplotlib PNGs at higher DPI |
| Dashboard | Single-page with dropdowns | Scrolling narrative with KPIs, choropleth map, guided story sections, country explorer |
| Projection | None | ARR-based 2030 SDG target projection per country |
| Statistical methods | Weighted averages, balanced panel | Pearson & partial correlation, OLS regression, ARR, income-controlled analysis |
| Policy link | General observations | Specific "What could help" section on AI health kiosks |

---

## Outputs

- `outputs/charts/` -- 7 PNG charts (200 dpi)
- `outputs/dashboard.html` -- Self-contained Plotly dashboard (offline-ready)
- `outputs/tableau_export.csv` -- Flat file for Tableau
- `outputs/sdg3_workbook.xlsx` -- Multi-sheet Excel workbook
- `outputs/analysis_results.json` -- Machine-readable analysis results
- `data/clean/` -- Cleaned long, wide, projections, access, and coverage tables

---

## Audience questions

### Q1. Newborns vs preventable disease: is the neonatal share rising?

World 2000: NMR = 30.3, U5MR = 76.7, neonatal share = 40%
World 2024: NMR = 17.2, U5MR = 37.4, neonatal share = 46%
Neonatal share is rising: 40% -> 46%

| Region | 2000 neo share | Latest neo share | Latest year |
|--------|---------------|-----------------|-------------|
| Aggregates | 50% | 51% | 2024 |
| Aggregates | 49% | 53% | 2024 |
| Aggregates | 48% | 54% | 2024 |
| Aggregates | 51% | 62% | 2024 |
| Aggregates | 55% | 56% | 2024 |
| Aggregates | 48% | 62% | 2024 |
| Aggregates | 26% | 37% | 2024 |

The neonatal share of under-5 deaths is **rising** globally. As post-neonatal causes (pneumonia, diarrhoea, malaria) have been tackled more effectively, the first 28 days of life now account for a larger fraction of child deaths. This shifts the policy priority toward skilled birth attendance, neonatal intensive care, and early postnatal visits.

### Q2. Focus countries: where are the most child deaths?

| Rank | Country | Deaths | Share of global | UHC index | SDG status |
|------|---------|-------:|----------------:|----------:|------------|
| 1 | Nigeria | 855,676 | 17.4% | 47 | Off track |
| 2 | India | 615,030 | 12.5% | 69 | On track |
| 3 | Congo, Dem. Rep. | 385,039 | 7.8% | 41 | Off track |
| 4 | Pakistan | 381,586 | 7.8% | 56 | Off track |
| 5 | Ethiopia | 181,228 | 3.7% | 33 | Off track |
| 6 | Niger | 118,445 | 2.4% | 39 | Off track |
| 7 | Bangladesh | 105,414 | 2.1% | 54 | Off track |
| 8 | Sudan | 101,879 | 2.1% | 48 | Off track |
| 9 | Tanzania | 86,317 | 1.8% | 49 | Off track |
| 10 | Uganda | 82,589 | 1.7% | 54 | Off track |

**Nigeria + Niger + the top 5 account for 51.5% of global under-5 deaths.**

### Q3. What would prove a kiosk improves access?

These World Bank indicators could serve as before/after measures for a kiosk pilot:

- **Births attended by skilled staff (%)** (SH.STA.BRTC.ZS) -- proxy for access to maternal/newborn care
- **DTP3 immunisation (%)** (SH.IMM.IDPT) -- routine immunisation coverage
- **Measles immunisation (%)** (SH.IMM.MEAS) -- vaccination reach

Latest values for the top 10 countries by under-5 deaths:

| Country | Births attended by skilled staff (%) | DTP3 immunisation (%) | Measles immunisation (%) |
|---------|-------:|-------:|-------:|
| Nigeria | 51 | 67 | 57 |
| India | 89 | 94 | 97 |
| Congo, Dem. Rep. | 85 | 65 | 55 |
| Pakistan | 68 | 87 | 86 |
| Ethiopia | 50 | 73 | 72 |
| Niger | 44 | 86 | 81 |
| Bangladesh | 59 | 97 | 96 |
| Sudan | 78 | 39 | 46 |
| Tanzania | 64 | 83 | 84 |
| Uganda | 74 | 91 | 90 |

A kiosk pilot would measure changes in these coverage rates in the pilot area vs a control area over 12-24 months. A statistically significant improvement in any of these indicators in the pilot district -- especially skilled birth attendance and immunisation uptake -- would constitute evidence that kiosks improve access.

---

*ISS Internship Cycle 2 | SDG 3.2.1 Analysis | Generated by summary.py*
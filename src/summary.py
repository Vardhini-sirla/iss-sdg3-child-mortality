"""
summary.py – Generate summary.md with key findings, methods, and reflection.
"""
import json, pathlib
import pandas as pd

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "outputs"
CLEAN = BASE / "data" / "clean"


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    with open(OUT / "analysis_results.json", encoding="utf-8") as f:
        R = json.load(f)

    proj = pd.read_csv(CLEAN / "projections.csv") if (CLEAN / "projections.csv").exists() else pd.DataFrame()

    # Extract key numbers
    wt = R.get("world_trend", [])
    first_u5mr = wt[0]["u5mr"] if wt else "?"
    first_yr = int(wt[0]["year"]) if wt else "?"
    latest_u5mr = wt[-1]["u5mr"] if wt else "?"
    latest_yr = int(wt[-1]["year"]) if wt else "?"
    pct = R.get("world_pct_decline", "?")
    sc = R.get("status_counts", {})
    off_pct = R.get("off_track_death_share", "?")
    corr = R.get("uhc_u5mr_corr", "?")
    partial_r = R.get("uhc_partial_corr", "?")
    partial_n = R.get("uhc_partial_n", "?")
    reg = R.get("regression", {})
    verdict = R.get("access_verdict", "Insufficient data.")
    hspend_corr = R.get("hspend_u5mr_corr", "?")

    sg = R.get("sex_gap", [])
    sex_line = ""
    if sg:
        g = sg[-1]
        sex_line = f"- **Sex gap**: Male U5MR ({g['male']:.1f}) exceeds female ({g['female']:.1f}) by {g['gap']:.1f} per 1,000 in the latest year, reflecting biological vulnerability."

    # Top improvers
    imp = R.get("improvers", [])
    imp_lines = ""
    if imp:
        top3 = imp[:3]
        imp_lines = ", ".join([f"{c['country']} ({c['pct_decline']:+.0f}%)" for c in top3])

    # Furthest from target
    fur = R.get("furthest", [])
    fur_lines = ""
    if fur:
        top3f = fur[:3]
        fur_lines = ", ".join([f"{c['country']} ({c['u5mr_latest']:.0f})" for c in top3f])

    n_countries = sum(sc.values()) if sc else "?"

    md = f"""# SDG 3.2.1 Under-5 Mortality Analysis -- Summary

## Indicator
**SDG 3.2.1**: Under-5 mortality rate (deaths per 1,000 live births).
Target: all countries at or below **25 per 1,000** by 2030.

---

## Key findings

1. **Global decline**: The world under-5 mortality rate fell from {first_u5mr:.1f} ({first_yr}) to {latest_u5mr:.1f} ({latest_yr}), a **{abs(pct):.0f}% decline** -- substantial progress, but not fast enough to meet the 2030 target globally.

2. **Off-track countries dominate deaths**: Of {n_countries} countries assessed, **{sc.get('Off track', '?')}** are off track for the 2030 target. These countries account for **{off_pct}%** of all under-5 deaths worldwide.

3. **Regional disparity**: Sub-Saharan Africa's share of global under-5 deaths has grown over time as other regions achieved faster mortality reductions. The region still carries the heaviest burden.

4. **Healthcare access matters -- even after controlling for income**: UHC service coverage and log(U5MR) show a Pearson correlation of **r = {corr}**. Controlling for log GDP per capita, the partial correlation is **r = {partial_r}** (n = {partial_n}). An OLS regression (log U5MR ~ UHC + log GDP pc) yields R-squared = {reg.get('r_squared', '?')}, with UHC coefficient p = {f"{reg['uhc_pval']:.2e}" if isinstance(reg.get('uhc_pval'), (int, float)) else reg.get('uhc_pval', '?')} and GDP coefficient p = {f"{reg['gdp_pval']:.2e}" if isinstance(reg.get('gdp_pval'), (int, float)) else reg.get('gdp_pval', '?')}. **{verdict}**

5. **Health spending (secondary)**: Log health expenditure per capita also correlates with log(U5MR) at **r = {hspend_corr}**, but spending and national income are highly collinear, so this largely reflects GDP rather than independent policy effort.

6. **Top improvers**: Countries with the fastest recent declines include {imp_lines if imp_lines else 'N/A'}. Targeted investment in maternal and child health drove many of these gains.

7. **Furthest from target**: The countries with the highest current U5MR include {fur_lines if fur_lines else 'N/A'}. These nations face compounding challenges of poverty, conflict, and weak health infrastructure.

{sex_line}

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

*ISS Internship Cycle 2 | SDG 3.2.1 Analysis | Generated by summary.py*
"""

    outpath = OUT / "summary.md"
    outpath.write_text(md.strip(), encoding="utf-8")
    print(f"Summary saved: {outpath}")
    print("\n=== summary.py complete ===")


if __name__ == "__main__":
    main()

"""
Story 04 -- Forecast Risk: Per country, sample from that country's own
rolling 5-year ARRs (2000-2024, >=3 windows required) and project
2024->2030 with 2,000 draws.

Classes: almost certain miss (>90%), at risk (50-90%), likely on track (<50%).
Countries already below 25 are reported separately as "already achieved".

The old residual-bootstrap method is documented in the story as a lesson
in why smoothed UN IGME series produce overconfident intervals.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from story_common import (
    load_wide, load_countries,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE
)

OUT = pathlib.Path(__file__).resolve().parent
np.random.seed(42)
print("Story 04: Forecast Risk")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
countries = load_countries()

TARGET = 25
N_DRAWS = 2000
WINDOW = 5          # 5-year rolling windows
MIN_WINDOWS = 3     # need at least 3 ARR observations per country

# -- 2. Compute rolling 5-year ARRs per country ----------------------------
def rolling_arrs(sub, window=WINDOW):
    """Compute rolling 5-year ARRs from a sorted country series."""
    sub = sub.sort_values("year").reset_index(drop=True)
    arrs = []
    years = sub["year"].values
    rates = sub["u5mr_total"].values
    for i in range(len(sub)):
        for j in range(i + 1, len(sub)):
            span = years[j] - years[i]
            if span == window:
                r0, r1 = rates[i], rates[j]
                if r0 > 0 and r1 > 0:
                    arr = 1 - (r1 / r0) ** (1 / span)
                    arrs.append(arr)
    return np.array(arrs)

# -- 3. Forecast per country -----------------------------------------------
results = []
already_achieved = []

for iso, grp in wide.groupby("iso3"):
    sub = grp[(grp["u5mr_total"].notna()) & (grp["year"] >= 2000)].sort_values("year")
    if len(sub) < 2:
        continue

    latest_rate = sub.iloc[-1]["u5mr_total"]
    latest_year = int(sub.iloc[-1]["year"])
    country_name = sub["country"].iloc[0] if "country" in sub.columns else iso

    # Countries already below 25 — report separately
    if latest_rate <= TARGET:
        already_achieved.append({
            "iso3": iso,
            "country": country_name,
            "latest_u5mr": latest_rate,
        })
        continue

    # Compute rolling ARRs
    arrs = rolling_arrs(sub, WINDOW)
    if len(arrs) < MIN_WINDOWS:
        continue

    # Monte Carlo: sample ARR from this country's own distribution, project forward
    years_to_2030 = 2030 - latest_year
    boot_2030 = np.empty(N_DRAWS)
    for d in range(N_DRAWS):
        sampled_arr = np.random.choice(arrs)
        boot_2030[d] = latest_rate * (1 - sampled_arr) ** years_to_2030

    p_miss = np.mean(boot_2030 > TARGET)
    median_pred = np.median(boot_2030)
    ci80 = np.percentile(boot_2030, [10, 90])
    ci95 = np.percentile(boot_2030, [2.5, 97.5])

    results.append({
        "iso3": iso,
        "country": country_name,
        "latest_u5mr": latest_rate,
        "n_arr_windows": len(arrs),
        "arr_median": np.median(arrs),
        "arr_sd": np.std(arrs),
        "median_2030": median_pred,
        "ci80_lo": ci80[0],
        "ci80_hi": ci80[1],
        "ci95_lo": ci95[0],
        "ci95_hi": ci95[1],
        "p_miss": p_miss,
    })

rdf = pd.DataFrame(results)
rdf["risk_class"] = pd.cut(rdf["p_miss"], bins=[-0.01, 0.50, 0.90, 1.01],
                            labels=["Likely on track", "At risk", "Almost certain miss"])

n_certain = (rdf["risk_class"] == "Almost certain miss").sum()
n_at_risk = (rdf["risk_class"] == "At risk").sum()
n_on_track = (rdf["risk_class"] == "Likely on track").sum()
n_already = len(already_achieved)

print(f"  Countries analysed (above 25): {len(rdf)}")
print(f"  Already achieved (<=25):       {n_already}")
print(f"  Almost certain miss (>90%):    {n_certain}")
print(f"  At risk (50-90%):              {n_at_risk}")
print(f"  Likely on track (<50%):        {n_on_track}")

# -- 4. Chart: interval plot for 20 closest calls --------------------------
rdf["dist_to_half"] = abs(rdf["p_miss"] - 0.5)
closest = rdf.nsmallest(20, "dist_to_half").sort_values("median_2030", ascending=True)

fig, ax = plt.subplots(figsize=FIGSIZE)
y_pos = range(len(closest))

for i, (_, row) in enumerate(closest.iterrows()):
    color = C["worsen"] if row["p_miss"] > 0.5 else C["improve"]
    ax.plot([row["ci95_lo"], row["ci95_hi"]], [i, i], color=color, linewidth=1, alpha=0.5)
    ax.plot([row["ci80_lo"], row["ci80_hi"]], [i, i], color=color, linewidth=3, alpha=0.7)
    ax.scatter(row["median_2030"], i, s=50, color=color, zorder=5, edgecolors="white")

ax.axvline(TARGET, color=C["dark"], linewidth=2, linestyle="--", alpha=0.7, zorder=1)
ax.text(TARGET + 0.5, len(closest) - 0.5, "SDG Target = 25", fontsize=9,
        color=C["dark"], fontweight="bold")

ax.set_yticks(list(y_pos))
ax.set_yticklabels([f"{row['country'][:20]} ({row['p_miss']*100:.0f}%)"
                    for _, row in closest.iterrows()], fontsize=8)
ax.set_xlabel("Projected 2030 U5MR (per 1,000 live births)")

style_ax(ax, "20 Closest-Call Countries: Rolling-ARR Monte Carlo 2030 Forecast\n"
             "(median + 80%/95% intervals; red = P(miss) > 50%)")
add_source(fig)
save_chart(fig, OUT / "forecast_risk.png")

# -- 5. Cover & key finding ------------------------------------------------
make_cover(
    f"{n_certain}",
    f"countries have >90% probability of missing the 25/1,000 target by 2030\n"
    f"({n_already} already below 25; {n_at_risk} at risk)",
    OUT / "medium_cover.png"
)

key_finding = (
    f"Of {len(rdf)} countries above 25/1,000 with sufficient rolling-ARR data, "
    f"{n_certain} have a >90% probability of missing the SDG target by 2030, "
    f"{n_at_risk} are at risk (50-90%), and {n_on_track} are likely on track (<50%). "
    f"An additional {n_already} countries have already achieved the target (latest U5MR <= 25). "
    f"Method: for each country, 2,000 draws sampled from its own rolling 5-year ARRs "
    f"(2000-2024, >= {MIN_WINDOWS} windows required), projected to 2030."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 04 -- Forecast Risk

## Decision question
Which countries risk missing the SDG 25/1,000 target by 2030?

## Why it matters
Identifying countries with the highest probability of missing the target helps ISS and partners prioritise resources where the gap is largest and intervention is most urgent.

## Data
- Under-5 mortality rate (SH.DYN.MORT), 2000-2024
- {len(rdf)} countries above 25/1,000 with {MIN_WINDOWS}+ rolling-ARR windows
- {n_already} countries already below 25/1,000 (reported separately)

## Method
Per country (latest U5MR > 25):
1. Compute all rolling {WINDOW}-year annual rates of reduction (ARR) from the 2000-2024 series.
2. Require >= {MIN_WINDOWS} valid ARR windows (ensures enough variation to sample from).
3. For each of {N_DRAWS:,} Monte Carlo draws, sample one ARR from that country's own distribution and project forward to 2030.
4. P(miss) = share of draws where projected 2030 U5MR > {TARGET}.
5. Classify: almost certain miss (P > 90%), at risk (50-90%), likely on track (P < 50%).
6. Countries already at or below 25/1,000 are excluded from the risk classification and reported as "already achieved".

## Key finding
{key_finding}

## Risk classification

| Class | Count |
|-------|------:|
| Almost certain miss (>90%) | {n_certain} |
| At risk (50-90%) | {n_at_risk} |
| Likely on track (<50%) | {n_on_track} |
| Already achieved (<=25) | {n_already} |

## Why we changed from residual bootstrap

An earlier version of this analysis used residual bootstrap on a log-linear trend (2010-2024). That method understated uncertainty because UN IGME mortality series are smoothed (model-based estimates, not raw vital registration). Resampling residuals from a smooth series produces artificially narrow confidence intervals, making the forecast appear more certain than it is.

The rolling-ARR method captures genuine variation in the pace of improvement across different periods within each country's history, producing wider and more honest intervals.

## So what / recommendation
Focus intensive support on the {n_certain} "almost certain miss" countries. The {n_at_risk} "at risk" countries represent the swing group where targeted intervention (including AI health kiosks) could tip the balance.

## Limitations
- Rolling ARRs assume that the range of past improvement rates is representative of future possibilities; structural breaks (conflict, pandemic) may fall outside this range.
- Countries with fewer than {MIN_WINDOWS} rolling windows are excluded, which may omit some fragile states with sparse data.
- Under-5 mortality data are modelled estimates in many countries, adding uncertainty not fully captured by this method.
- Countries already below 25 could regress, but this analysis does not model backsliding.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Which Countries Will Miss the Child Mortality Target? A Rolling-ARR Forecast"
subtitle: "{N_DRAWS:,} simulations per country reveal the probability landscape for SDG 3.2.1"
tags: [Child Mortality, SDG 3, Forecasting, Monte Carlo, International Development]
---

The SDG target is clear: no country should have an under-5 mortality rate above 25 per 1,000 live births by 2030. But how likely is each country to miss it?

I built a Monte Carlo forecasting model during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). For each of {len(rdf)} countries currently above 25/1,000, I sampled from that country's own history to generate a distribution of possible 2030 outcomes.

## The approach

For each country, I computed all rolling {WINDOW}-year annual rates of reduction (ARR) from the 2000-2024 mortality series. This gives a distribution of improvement speeds that the country has actually demonstrated. Then for each of {N_DRAWS:,} draws, I sampled one ARR and projected the current rate forward to 2030.

This replaced an earlier residual-bootstrap method that produced overconfident intervals. The problem: UN IGME mortality series are smoothed model estimates, not raw data. Resampling residuals from a smooth curve produces artificially tight bands. The rolling-ARR approach captures genuine variation in improvement pace across different periods.

## What I found

![Forecast risk intervals](forecast_risk.png)

{key_finding}

The chart shows the 20 countries with probabilities closest to 50% -- the swing group. Each horizontal line shows the median projection (dot), 80% interval (thick bar), and 95% interval (thin line). Red countries have a greater than 50% chance of missing the target; green are more likely to make it.

## What it means for ISS

The {n_certain} "almost certain miss" countries need structural change, not marginal acceleration. The {n_at_risk} "at risk" countries are where targeted intervention -- including AI health kiosks -- could tip the balance. The {n_already} countries already below 25 show that the target is achievable.

## What I am unsure about

Rolling ARRs assume that a country's past range of improvement speeds bounds its future. But conflicts, pandemics, or policy breakthroughs can produce rates of change outside the historical range. Countries with sparse data (fewer than {MIN_WINDOWS} rolling windows) are excluded, which may omit some of the most fragile states.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/04_forecast_risk).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 04 complete.")

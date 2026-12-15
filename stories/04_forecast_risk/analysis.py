"""
Story 04 -- Forecast Risk: Per country, log-linear trend 2010-2024,
bootstrap residuals (2,000 draws) for a 2030 interval; P(miss 25).
Classes: almost certain miss (>90%), at risk (50-90%), likely on track (<50%).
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

MIN_POINTS = 3
MIN_SPAN = 4
N_BOOT = 2000
TARGET = 25

# -- 2. Bootstrap forecast per country -------------------------------------
results = []

for iso, grp in wide.groupby("iso3"):
    sub = grp[(grp["u5mr_total"].notna()) & (grp["year"] >= 2010)].sort_values("year")
    if len(sub) < MIN_POINTS:
        continue
    span = sub["year"].max() - sub["year"].min()
    if span < MIN_SPAN:
        continue

    y = np.log(sub["u5mr_total"].values)
    x = sub["year"].values - 2010
    n = len(x)

    # OLS fit
    slope, intercept = np.polyfit(x, y, 1)
    fitted = intercept + slope * x
    resid = y - fitted
    x_2030 = 2030 - 2010

    # Bootstrap residuals
    boot_2030 = []
    for _ in range(N_BOOT):
        boot_resid = np.random.choice(resid, size=n, replace=True)
        boot_y = fitted + boot_resid
        b_slope, b_intercept = np.polyfit(x, boot_y, 1)
        pred = np.exp(b_intercept + b_slope * x_2030)
        boot_2030.append(pred)

    boot_2030 = np.array(boot_2030)
    p_miss = np.mean(boot_2030 > TARGET)
    median_pred = np.median(boot_2030)
    ci80 = np.percentile(boot_2030, [10, 90])
    ci95 = np.percentile(boot_2030, [2.5, 97.5])

    country_name = sub["country"].iloc[0] if "country" in sub.columns else iso

    results.append({
        "iso3": iso,
        "country": country_name,
        "latest_u5mr": sub["u5mr_total"].iloc[-1],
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

print(f"  Countries analysed: {len(rdf)}")
print(f"  Almost certain miss (>90%): {n_certain}")
print(f"  At risk (50-90%): {n_at_risk}")
print(f"  Likely on track (<50%): {n_on_track}")

# -- 3. Chart: interval plot for 20 closest calls --------------------------
# "Closest calls" = countries with p_miss closest to 0.5
rdf["dist_to_half"] = abs(rdf["p_miss"] - 0.5)
closest = rdf.nsmallest(20, "dist_to_half").sort_values("median_2030", ascending=True)

fig, ax = plt.subplots(figsize=FIGSIZE)
y_pos = range(len(closest))

# 95% CI (thin line)
for i, (_, row) in enumerate(closest.iterrows()):
    color = C["worsen"] if row["p_miss"] > 0.5 else C["improve"]
    ax.plot([row["ci95_lo"], row["ci95_hi"]], [i, i], color=color, linewidth=1, alpha=0.5)
    # 80% CI (thick line)
    ax.plot([row["ci80_lo"], row["ci80_hi"]], [i, i], color=color, linewidth=3, alpha=0.7)
    # Median dot
    ax.scatter(row["median_2030"], i, s=50, color=color, zorder=5, edgecolors="white")

ax.axvline(TARGET, color=C["dark"], linewidth=2, linestyle="--", alpha=0.7, zorder=1)
ax.text(TARGET + 0.5, len(closest) - 0.5, "SDG Target = 25", fontsize=9,
        color=C["dark"], fontweight="bold")

ax.set_yticks(list(y_pos))
ax.set_yticklabels([f"{row['country'][:20]} ({row['p_miss']*100:.0f}%)"
                    for _, row in closest.iterrows()], fontsize=8)
ax.set_xlabel("Projected 2030 U5MR (per 1,000 live births)")

style_ax(ax, "20 Closest-Call Countries: Bootstrapped 2030 U5MR Forecast\n"
             "(median + 80%/95% intervals; red = P(miss) > 50%)")
add_source(fig)
save_chart(fig, OUT / "forecast_risk.png")

# -- 4. Cover & key finding ------------------------------------------------
make_cover(
    f"{n_certain}",
    f"countries have >90% probability of missing the 25/1,000 target by 2030",
    OUT / "medium_cover.png"
)

key_finding = (
    f"Of {len(rdf)} countries with sufficient trend data, {n_certain} have a >90% probability "
    f"of missing the SDG 25/1,000 target by 2030, {n_at_risk} are at risk (50-90%), "
    f"and {n_on_track} are likely on track (<50%)."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 5. story.md -----------------------------------------------------------
story_md = f"""# Story 04 -- Forecast Risk

## Decision question
Which countries risk missing the SDG 25/1,000 target by 2030?

## Why it matters
Identifying countries with the highest probability of missing the target helps ISS and partners prioritise resources where the gap is largest and intervention is most urgent.

## Data
- Under-5 mortality rate (SH.DYN.MORT), 2010-2024
- {len(rdf)} countries with {MIN_POINTS}+ data points spanning {MIN_SPAN}+ years

## Method
Per country:
1. Fit a log-linear trend: log(U5MR) = a + b * year, using data from 2010 to latest.
2. Bootstrap residuals ({N_BOOT:,} draws) to generate a distribution of 2030 projections.
3. P(miss) = share of bootstrap draws where projected 2030 U5MR > {TARGET}.
4. Classify: almost certain miss (P > 90%), at risk (50-90%), likely on track (P < 50%).
5. Trend requires {MIN_POINTS}+ observations spanning {MIN_SPAN}+ years; countries with less are excluded.

## Key finding
{key_finding}

## Risk classification

| Class | Count |
|-------|------:|
| Almost certain miss (>90%) | {n_certain} |
| At risk (50-90%) | {n_at_risk} |
| Likely on track (<50%) | {n_on_track} |

## So what / recommendation
Focus intensive support on the {n_certain} "almost certain miss" countries. The {n_at_risk} "at risk" countries represent the swing group where targeted intervention (including AI health kiosks) could tip the balance.

## Limitations
- Log-linear extrapolation assumes a steady trend; actual progress may accelerate or stall.
- Bootstrap residuals assume independent, identically distributed errors; autocorrelation may understate uncertainty.
- Countries with fewer than {MIN_POINTS} data points are excluded, which may omit some fragile states.
- Under-5 mortality data are modelled estimates in many countries, adding uncertainty not captured by the bootstrap.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 6. article.md ---------------------------------------------------------
article_md = f"""---
title: "Which Countries Will Miss the Child Mortality Target? A Bootstrap Forecast"
subtitle: "2,000 simulations per country reveal the probability landscape for SDG 3.2.1"
tags: [Child Mortality, SDG 3, Forecasting, Bootstrap, International Development]
---

The SDG target is clear: no country should have an under-5 mortality rate above 25 per 1,000 live births by 2030. But how likely is each country to miss it?

I built a bootstrap forecasting model during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). For each of {len(rdf)} countries, I fit a log-linear trend to mortality data from 2010 onward, then resampled the residuals {N_BOOT:,} times to generate a distribution of possible 2030 outcomes.

## The approach

A log-linear model assumes that mortality declines at a roughly constant percentage rate each year -- a reasonable first approximation supported by the global trend. The bootstrap adds uncertainty by reshuffling the year-to-year noise, producing not a single point forecast but a range.

For each draw, I ask: does the projected 2030 rate exceed 25? The share of draws that say "yes" is the probability of missing the target.

## What I found

![Forecast risk intervals](forecast_risk.png)

{key_finding}

The chart shows the 20 countries with probabilities closest to 50% -- the swing group. Each horizontal line shows the median projection (dot), 80% interval (thick bar), and 95% interval (thin line). Red countries have a greater than 50% chance of missing the target; green are more likely to make it.

## What it means for ISS

The {n_certain} "almost certain miss" countries need structural change, not marginal acceleration. The {n_at_risk} "at risk" countries are where targeted intervention -- including AI health kiosks -- could tip the balance. These are the countries where the investment case is strongest, because a modest improvement in the rate of decline could move them from miss to hit.

## What I am unsure about

Log-linear extrapolation assumes a steady trend, but pandemics, conflicts, and policy changes can cause sharp breaks. Bootstrap residuals assume independent errors, so autocorrelation (momentum in improvements or stalls) may be underestimated. And the underlying mortality data are modelled estimates for many countries, adding a layer of uncertainty the bootstrap does not capture.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/04_forecast_risk).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 04 complete.")

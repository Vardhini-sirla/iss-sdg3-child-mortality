"""
Story 08 -- Convergence: Are high-mortality countries catching up?
Beta convergence: ARR 2015-2024 vs 2015 level.
Sigma convergence: spread of log U5MR over time.
Chart: two panels.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from story_common import (
    load_wide, load_countries,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE
)

OUT = pathlib.Path(__file__).resolve().parent
print("Story 08: Convergence")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
countries = load_countries()

MIN_POINTS = 3
MIN_SPAN = 4

# -- 2. Beta convergence: ARR vs 2015 level --------------------------------
results = []
for iso, grp in wide.groupby("iso3"):
    sub = grp[(grp["u5mr_total"].notna()) & (grp["year"] >= 2015)].sort_values("year")
    if len(sub) < MIN_POINTS:
        continue
    span = sub["year"].max() - sub["year"].min()
    if span < MIN_SPAN:
        continue
    r_start = sub.iloc[0]["u5mr_total"]
    r_end = sub.iloc[-1]["u5mr_total"]
    if r_start <= 0 or r_end <= 0:
        continue
    n_years = sub.iloc[-1]["year"] - sub.iloc[0]["year"]
    arr = (1 - (r_end / r_start) ** (1 / n_years)) * 100  # as percentage
    results.append({
        "iso3": iso,
        "country": sub.iloc[0]["country"],
        "u5mr_2015": r_start,
        "u5mr_latest": r_end,
        "arr_pct": arr,
        "log_u5mr_2015": np.log(r_start),
    })

bdf = pd.DataFrame(results)
print(f"  Countries for beta convergence: {len(bdf)}")

# OLS: ARR ~ log(U5MR_2015)
slope, intercept, r, p, se = stats.linregress(bdf["log_u5mr_2015"], bdf["arr_pct"])
print(f"  Beta convergence slope: {slope:.3f} ({('p<0.001' if p < 0.001 else f'p={p:.3f}')})")

# -- 3. Sigma convergence: SD of log U5MR over time ------------------------
sigma_data = []
for yr in sorted(wide["year"].unique()):
    sub = wide[(wide["year"] == yr) & wide["u5mr_total"].notna() & (wide["u5mr_total"] > 0)]
    if len(sub) >= 20:
        sigma_data.append({
            "year": yr,
            "sd_log": np.log(sub["u5mr_total"]).std(),
            "n": len(sub),
        })
sdf = pd.DataFrame(sigma_data)

# Trend in sigma
if len(sdf) >= 3:
    s_slope, s_intercept, s_r, s_p, s_se = stats.linregress(sdf["year"], sdf["sd_log"])
    sigma_trend = f"{s_slope:.4f} per year ({'p<0.001' if s_p < 0.001 else f'p={s_p:.3f}'})"
else:
    sigma_trend = "insufficient data"
    s_slope = 0

print(f"  Sigma trend: {sigma_trend}")

# -- 4. Chart: two panels ---------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIGSIZE)

# Panel 1: Beta convergence scatter
ax1.scatter(bdf["log_u5mr_2015"], bdf["arr_pct"], s=25, alpha=0.5,
            color=C["primary"], edgecolors="none")

# Fit line
x_line = np.linspace(bdf["log_u5mr_2015"].min(), bdf["log_u5mr_2015"].max(), 100)
ax1.plot(x_line, intercept + slope * x_line, color=C["accent"], linewidth=2)

# Label a few extremes
for _, row in bdf.nlargest(3, "arr_pct").iterrows():
    ax1.annotate(row["country"][:12], (row["log_u5mr_2015"], row["arr_pct"]),
                fontsize=7, color=C["improve"])
for _, row in bdf.nsmallest(3, "arr_pct").iterrows():
    ax1.annotate(row["country"][:12], (row["log_u5mr_2015"], row["arr_pct"]),
                fontsize=7, color=C["worsen"])

p_str = "p<0.001" if p < 0.001 else f"p={p:.3f}"
style_ax(ax1, f"Beta Convergence: ARR vs 2015 U5MR\n(slope={slope:.2f}, {p_str})")
ax1.set_xlabel("log(U5MR in 2015)")
ax1.set_ylabel("Annual Rate of Reduction (%)")
ax1.axhline(0, color=C["grey"], linewidth=0.5)

# Panel 2: Sigma convergence
ax2.plot(sdf["year"], sdf["sd_log"], color=C["primary"], linewidth=2, marker="o", markersize=4)
ax2.plot(sdf["year"], s_intercept + s_slope * sdf["year"], color=C["accent"],
         linewidth=2, linestyle="--")

style_ax(ax2, f"Sigma Convergence: Spread of log(U5MR)\n(trend={s_slope:.4f}/yr)")
ax2.set_xlabel("Year")
ax2.set_ylabel("SD of log(U5MR)")

fig.suptitle("Are High-Mortality Countries Catching Up?", fontsize=16, fontweight="bold", y=1.02)
add_source(fig)
fig.tight_layout(rect=[0, 0.03, 1, 0.98])
save_chart(fig, OUT / "convergence.png")

# -- 5. Cover & key finding ------------------------------------------------
converging = "Yes" if slope > 0 else "No"
narrowing = "narrowing" if s_slope < 0 else "widening"

make_cover(
    f"slope = {slope:.2f}",
    f"{'Converging' if slope > 0 else 'Diverging'}: higher-mortality countries show {'faster' if slope > 0 else 'slower'} decline",
    OUT / "medium_cover.png"
)

key_finding = (
    f"Beta convergence: countries with higher 2015 U5MR show {'faster' if slope > 0 else 'slower'} "
    f"annual rates of reduction (slope={slope:.2f}, {p_str}). "
    f"Sigma convergence: the spread of log(U5MR) is {narrowing} at {abs(s_slope):.4f} per year. "
    f"{'High-mortality countries are catching up.' if slope > 0 and s_slope < 0 else 'The pattern is mixed.'}"
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 08 -- Convergence

## Decision question
Are high-mortality countries catching up?

## Why it matters
If high-mortality countries are converging toward the global average, existing efforts may be working. If they are diverging, targeted intervention is more urgent.

## Data
- Under-5 mortality rate (SH.DYN.MORT), 2000-2024
- {len(bdf)} countries with {MIN_POINTS}+ data points spanning {MIN_SPAN}+ years since 2015

## Method
1. **Beta convergence**: Regress the annual rate of reduction (ARR, 2015-latest) on log(U5MR in 2015). A positive slope means countries starting higher are declining faster.
2. **Sigma convergence**: Track the standard deviation of log(U5MR) across countries over time. A declining trend means the distribution is narrowing.

## Key finding
{key_finding}

## So what / recommendation
{'The convergence pattern is encouraging but insufficient to close the gap by 2030. Targeted support for the slowest-improving countries remains essential.' if slope > 0 else 'Without convergence, the gap between high- and low-mortality countries will persist or widen. Intervention is urgently needed.'}

## Limitations
- ARR assumes log-linear decline; countries with non-monotonic trends may be mischaracterised.
- Sigma convergence is affected by country composition changes (data availability varies by year).
- Countries with fewer than {MIN_POINTS} data points are excluded, which may bias toward countries with better monitoring.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Are High-Mortality Countries Catching Up? A Convergence Test"
subtitle: "Beta and sigma convergence reveal whether the global child mortality gap is closing"
tags: [Child Mortality, SDG 3, Convergence, Data Analysis, International Development]
---

Is the gap between the best and worst performers on child mortality closing? Or are some countries being left behind?

I tested this during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS), using two classic convergence tests from the economic growth literature.

## Beta convergence

If countries with higher initial mortality rates are declining faster, there is beta convergence. I regressed the annual rate of reduction (ARR) since 2015 on the log of the 2015 U5MR across {len(bdf)} countries.

The slope is {slope:.2f} ({p_str}). {'A positive slope confirms that countries starting with higher mortality are indeed declining faster -- but the question is whether the pace is fast enough.' if slope > 0 else 'A non-positive slope suggests that high-mortality countries are not declining any faster than others.'}

## Sigma convergence

Beta convergence is necessary but not sufficient. The spread of outcomes also needs to narrow. I tracked the standard deviation of log(U5MR) across all countries from 2000 to the latest year.

The spread is {narrowing} at {abs(s_slope):.4f} per year. {'Combined with the positive beta slope, this confirms genuine convergence.' if slope > 0 and s_slope < 0 else 'The sigma trend complicates the picture.'}

![Convergence panels](convergence.png)

## What it means for ISS

{key_finding}

Convergence does not mean equality is near. Even with {'positive' if slope > 0 else 'mixed'} convergence, the gap between the highest- and lowest-mortality countries remains enormous. The SDG target of 25 per 1,000 by 2030 requires acceleration, not just convergence.

## What I am unsure about

Country composition changes over time as data availability improves. This can affect sigma convergence independently of actual mortality changes. The ARR measure also masks non-linear trajectories -- a country that improved rapidly and then stalled would still show a moderate ARR.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/08_convergence).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 08 complete.")

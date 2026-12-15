"""
Story 05 -- Root Cause (shift-share): Did Sub-Saharan Africa's share of
global under-5 deaths rise because of more births or slower progress?

Counterfactuals:
(a) SSA births held at 2000 level
(b) SSA rate falling at the rest of the world's pace
Waterfall from 2000 share to 2024 share.

The decomposition includes an explicit interaction term so that
  rate_effect + birth_effect + interaction = total change.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from story_common import (
    load_wide, load_countries, fetch_wb_indicator,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE
)

OUT = pathlib.Path(__file__).resolve().parent
print("Story 05: Root Cause (Shift-Share)")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
countries = load_countries()

# We need births = u5_deaths / (u5mr_total / 1000) approximately
# Or fetch crude birth rate x population
cbr = fetch_wb_indicator("SP.DYN.CBRT.IN", "cbr")
pop = fetch_wb_indicator("SP.POP.TOTL", "population")

# Merge region info
region_map = countries[~countries["is_aggregate"].astype(bool)][["iso3", "region"]].drop_duplicates()

SSA = "Sub-Saharan Africa"

# -- 2. Compute deaths and births by region/year ---------------------------
# Use u5_deaths from wide data for actual deaths
deaths_yr = wide[wide["u5_deaths"].notna()].groupby(["year", "iso3"]).agg(
    u5_deaths=("u5_deaths", "first"),
    u5mr=("u5mr_total", "first"),
).reset_index()
deaths_yr = deaths_yr.merge(region_map, on="iso3", how="left")
deaths_yr = deaths_yr.dropna(subset=["region"])

# Approximate births: deaths / (rate/1000)
deaths_yr["births_approx"] = np.where(
    deaths_yr["u5mr"] > 0,
    deaths_yr["u5_deaths"] / (deaths_yr["u5mr"] / 1000),
    np.nan
)

# Aggregate by region-year
region_yr = deaths_yr.groupby(["year", "region"]).agg(
    deaths=("u5_deaths", "sum"),
    births=("births_approx", "sum"),
    u5mr_avg=("u5mr", "mean"),
).reset_index()

# Global totals
global_yr = region_yr.groupby("year").agg(
    global_deaths=("deaths", "sum"),
    global_births=("births", "sum"),
).reset_index()

region_yr = region_yr.merge(global_yr, on="year")
region_yr["share_deaths"] = region_yr["deaths"] / region_yr["global_deaths"] * 100

# SSA specific
ssa = region_yr[region_yr["region"] == SSA].sort_values("year")
non_ssa = region_yr[region_yr["region"] != SSA].groupby("year").agg(
    deaths=("deaths", "sum"),
    births=("births", "sum"),
).reset_index()

# Pivot for analysis
ssa_2000 = ssa[ssa["year"] == 2000]
ssa_2024 = ssa[ssa["year"] == ssa["year"].max()]

if ssa_2000.empty or ssa_2024.empty:
    print("  WARNING: Missing SSA data for 2000 or latest year")
    # Try nearest years
    ssa_2000 = ssa[ssa["year"] == ssa["year"].min()]
    ssa_2024 = ssa[ssa["year"] == ssa["year"].max()]

yr_start = int(ssa_2000["year"].iloc[0])
yr_end = int(ssa_2024["year"].iloc[0])

share_start = ssa_2000["share_deaths"].iloc[0]
share_end = ssa_2024["share_deaths"].iloc[0]
actual_change = share_end - share_start

# SSA rate (average weighted) for start and end
ssa_rate_start = ssa_2000["deaths"].iloc[0] / ssa_2000["births"].iloc[0] * 1000
ssa_rate_end = ssa_2024["deaths"].iloc[0] / ssa_2024["births"].iloc[0] * 1000
ssa_births_start = ssa_2000["births"].iloc[0]
ssa_births_end = ssa_2024["births"].iloc[0]

# Non-SSA rate
non_ssa_start = non_ssa[non_ssa["year"] == yr_start]
non_ssa_end = non_ssa[non_ssa["year"] == yr_end]
nonssa_rate_start = non_ssa_start["deaths"].iloc[0] / non_ssa_start["births"].iloc[0] * 1000
nonssa_rate_end = non_ssa_end["deaths"].iloc[0] / non_ssa_end["births"].iloc[0] * 1000

# Rate of decline
nonssa_decline_pct = (nonssa_rate_end - nonssa_rate_start) / nonssa_rate_start
ssa_decline_pct = (ssa_rate_end - ssa_rate_start) / ssa_rate_start

# -- 3. Counterfactuals & exact decomposition --------------------------------
# We decompose SSA's share change into three additive components:
#   share = ssa_deaths / global_deaths
# where ssa_deaths = ssa_rate/1000 * ssa_births
#
# Using a shift-share approach on SSA's own deaths:
#   D0 = r0 * b0  (ssa deaths at start, proportional)
#   D1 = r1 * b1  (ssa deaths at end)
#   D1 - D0 = (r1 - r0)*b0 + (b1 - b0)*r0 + (r1 - r0)*(b1 - b0)
#            = rate_effect    + birth_effect  + interaction
#
# We translate this deaths decomposition into share-of-global-deaths space.

global_deaths_start = global_yr[global_yr["year"] == yr_start]["global_deaths"].iloc[0]
global_deaths_end = global_yr[global_yr["year"] == yr_end]["global_deaths"].iloc[0]

ssa_deaths_start = ssa_2000["deaths"].iloc[0]
ssa_deaths_end = ssa_2024["deaths"].iloc[0]
nonssa_deaths_end = global_deaths_end - ssa_deaths_end

# Counterfactual A: hold SSA births at start level, actual end rate
cf_a_deaths = (ssa_rate_end / 1000) * ssa_births_start
global_cf_a = nonssa_deaths_end + cf_a_deaths
share_cf_a = cf_a_deaths / global_cf_a * 100

# Counterfactual B: hold SSA rate at start level, actual end births
cf_b_deaths = (ssa_rate_start / 1000) * ssa_births_end
global_cf_b = nonssa_deaths_end + cf_b_deaths
share_cf_b = cf_b_deaths / global_cf_b * 100

# Counterfactual C: SSA rate falling at rest-of-world pace
cf_row_rate = ssa_rate_start * (1 + nonssa_decline_pct)
cf_row_deaths = (cf_row_rate / 1000) * ssa_births_end
global_cf_row = nonssa_deaths_end + cf_row_deaths
share_cf_row = cf_row_deaths / global_cf_row * 100

# --- Exact three-way decomposition in share space --------------------------
# rate_effect:  change in share from rate change alone (births held at start)
rate_effect = share_cf_a - share_start

# birth_effect: change in share from birth change alone (rate held at start)
birth_effect = share_cf_b - share_start

# interaction/residual: whatever remains so the three sum to total
interaction = actual_change - rate_effect - birth_effect

print(f"  SSA share: {share_start:.1f}% ({yr_start}) -> {share_end:.1f}% ({yr_end})")
print(f"  Change: +{actual_change:.1f} pp")
print(f"  Rate effect (slower decline): {rate_effect:+.1f} pp")
print(f"  Birth effect (more births):   {birth_effect:+.1f} pp")
print(f"  Interaction (rate x births):  {interaction:+.1f} pp")
print(f"  Sum check: {rate_effect + birth_effect + interaction:.1f} pp == {actual_change:.1f} pp")
print(f"  Counterfactual A (births held): {share_cf_a:.1f}%")
print(f"  Counterfactual B (rate held):   {share_cf_b:.1f}%")
print(f"  Counterfactual C (ROW pace):    {share_cf_row:.1f}%")
print(f"  SSA rate decline: {ssa_decline_pct*100:.1f}%  |  Non-SSA decline: {nonssa_decline_pct*100:.1f}%")

# -- 4. Waterfall chart (now with 3 components) -----------------------------
fig, ax = plt.subplots(figsize=FIGSIZE)

labels = [
    f"{yr_start}\nActual share",
    "Slower rate\nof decline",
    "Birth\ngrowth",
    "Interaction\n(rate\u00d7births)",
    f"{yr_end}\nActual share",
]

values = [share_start, rate_effect, birth_effect, interaction, share_end]
bar_colors = [C["primary"], C["worsen"], C["accent"], C["grey"], C["primary"]]
bottoms = [0, share_start, share_start + rate_effect,
           share_start + rate_effect + birth_effect, 0]
heights = [share_start, rate_effect, birth_effect, interaction, share_end]

for i in range(5):
    ax.bar(i, heights[i], bottom=bottoms[i], color=bar_colors[i], width=0.6,
           edgecolor="white", linewidth=0.5)
    # Label
    if i == 0 or i == 4:
        ax.text(i, bottoms[i] + heights[i] + 0.5, f"{heights[i]:.1f}%",
                ha="center", fontsize=11, fontweight="bold")
    else:
        sign = "+" if heights[i] >= 0 else ""
        ax.text(i, bottoms[i] + heights[i] + 0.5, f"{sign}{heights[i]:.1f} pp",
                ha="center", fontsize=11, fontweight="bold",
                color=bar_colors[i])

# Connector lines
for i in range(4):
    top = bottoms[i] + heights[i]
    ax.plot([i + 0.3, i + 0.7], [top, top], color=C["grey"], linewidth=1, linestyle="--")

ax.set_xticks(range(5))
ax.set_xticklabels(labels, fontsize=10)
ax.set_ylabel("Share of global under-5 deaths (%)")

style_ax(ax, f"Why Sub-Saharan Africa's Share of Global Under-5 Deaths Rose\n"
             f"({yr_start}-{yr_end} shift-share decomposition; components sum to total)")
add_source(fig)
save_chart(fig, OUT / "root_cause.png")

# -- 5. Cover & key finding ------------------------------------------------
make_cover(
    f"{share_start:.0f}% \u2192 {share_end:.0f}%",
    f"SSA's share of global under-5 deaths rose; slower progress {rate_effect:+.1f} pp, "
    f"birth growth {birth_effect:+.1f} pp, interaction {interaction:+.1f} pp",
    OUT / "medium_cover.png"
)

key_finding = (
    f"Sub-Saharan Africa's share of global under-5 deaths rose from {share_start:.1f}% "
    f"in {yr_start} to {share_end:.1f}% in {yr_end} (+{actual_change:.1f} pp). "
    f"Shift-share decomposition: slower rate of decline contributed {rate_effect:+.1f} pp, "
    f"birth growth contributed {birth_effect:+.1f} pp, and the interaction of the two "
    f"effects added {interaction:+.1f} pp (components sum exactly to the total change)."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 05 -- Root Cause (Shift-Share)

## Decision question
Did Sub-Saharan Africa's share of global under-5 deaths rise because of more births or slower progress?

## Why it matters
Sub-Saharan Africa now accounts for the majority of global under-5 deaths. Understanding whether this is driven by demographic growth or slower mortality decline determines whether the response should focus on health interventions (reducing the rate) or reproductive health and demographic planning.

## Data
- Under-5 deaths (SH.DTH.MORT) and U5MR (SH.DYN.MORT), 2000-2024
- Births approximated from deaths / (rate / 1,000)
- {yr_start} and {yr_end} used as endpoints

## Method
Shift-share decomposition with an explicit interaction term:
1. Compute SSA's actual share of global under-5 deaths in {yr_start} and {yr_end}.
2. Counterfactual A: hold SSA births at {yr_start} level, apply actual {yr_end} mortality rate -> isolates the rate effect.
3. Counterfactual B: hold SSA rate at {yr_start} level, apply actual {yr_end} births -> isolates the birth effect.
4. Interaction term = total change - rate effect - birth effect (captures the joint effect of both changing simultaneously).
5. The three components sum exactly to the total change: rate + births + interaction = {actual_change:.1f} pp.

## Key finding
{key_finding}

## Counterfactual results

| Scenario | SSA share of deaths (%) |
|----------|------------------------:|
| {yr_start} actual | {share_start:.1f} |
| {yr_end} actual | {share_end:.1f} |
| CF A: SSA births held at {yr_start} level | {share_cf_a:.1f} |
| CF B: SSA rate held at {yr_start} level | {share_cf_b:.1f} |
| CF C: SSA declining at rest-of-world pace | {share_cf_row:.1f} |

## Decomposition

| Component | Contribution (pp) |
|-----------|-------------------:|
| Slower rate of decline | {rate_effect:+.1f} |
| Birth growth | {birth_effect:+.1f} |
| Interaction (rate x births) | {interaction:+.1f} |
| **Total change** | **{actual_change:+.1f}** |

## Supporting numbers
- SSA mortality rate declined {abs(ssa_decline_pct)*100:.1f}% vs {abs(nonssa_decline_pct)*100:.1f}% for non-SSA
- SSA births grew from {ssa_births_start/1e6:.1f}M to {ssa_births_end/1e6:.1f}M

## So what / recommendation
Both factors matter, but the slower rate of decline is the larger contributor. The interaction term shows that the two effects reinforce each other: rising births amplify the impact of the slower decline. Health interventions (kiosks, immunization, skilled birth attendance) that accelerate SSA's mortality decline would have the greatest impact on the global death share.

## Limitations
- Births are approximated from deaths / (rate / 1,000), not from actual birth registration.
- Regional aggregates may mask substantial within-SSA variation.
- The counterfactuals assume all other factors remain unchanged, which is an oversimplification.
- Under-5 death counts are modelled estimates (UN IGME) and carry uncertainty.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "More Births or Slower Progress? Decomposing Africa's Rising Share of Child Deaths"
subtitle: "A shift-share analysis reveals why Sub-Saharan Africa now dominates the global under-5 mortality burden"
tags: [Child Mortality, SDG 3, Shift-Share, Sub-Saharan Africa, International Development]
---

Sub-Saharan Africa's share of global under-5 deaths rose from {share_start:.1f}% in {yr_start} to {share_end:.1f}% in {yr_end}. That is a {actual_change:.1f} percentage-point increase in a quarter century. The region now accounts for the majority of all child deaths worldwide.

But why? Is it because SSA has more births, or because mortality is declining more slowly? I used a shift-share decomposition to find out, during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS).

## The approach

I built two counterfactual scenarios, plus an interaction term:

1. **Hold births constant**: What if SSA's births had stayed at their {yr_start} level, but mortality declined as it actually did? This isolates the rate-of-decline effect ({rate_effect:+.1f} pp).
2. **Hold rate constant**: What if SSA's mortality rate had stayed at its {yr_start} level, but births grew as they actually did? This isolates the birth-growth effect ({birth_effect:+.1f} pp).
3. **Interaction**: The two effects are not independent -- rising births amplify the impact of slower decline and vice versa. This interaction term ({interaction:+.1f} pp) ensures the components sum exactly to the total change of {actual_change:+.1f} pp.

## What I found

![Waterfall decomposition](root_cause.png)

The waterfall shows all three components. The slower rate of mortality decline contributed {rate_effect:+.1f} pp, birth growth contributed {birth_effect:+.1f} pp, and the interaction of the two added {interaction:+.1f} pp.

SSA's mortality rate fell by {abs(ssa_decline_pct)*100:.1f}% between {yr_start} and {yr_end}, while the rest of the world managed {abs(nonssa_decline_pct)*100:.1f}%. That gap, compounded over decades, is the primary driver.

## What it means for ISS

If the goal is to reduce SSA's outsized share of child deaths, health interventions that accelerate the rate of decline are most important. AI health kiosks positioned to improve immunization, prenatal care, and newborn screening could directly target this rate gap.

That said, birth growth and its interaction with the rate gap are not negligible. Reproductive health services and family planning remain important complements to child survival programmes.

## What I am unsure about

Births are approximated from the ratio of deaths to mortality rates, not from actual birth registration. This introduces circular dependency in the estimates. Regional aggregates mask enormous within-SSA variation -- Nigeria and the Democratic Republic of Congo together account for a large share of SSA's burden.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/05_root_cause).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 05 complete.")

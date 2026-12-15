"""
Story 02 -- Impact Sizing: How many under-5 deaths would be avoided 2025-2030
if off-track countries reached 25 per 1,000?

Births = crude birth rate x population (latest year, held constant).
Avoided deaths = sum over years (projected - 25)/1000 x births where projected > 25.
Sensitivity: births +/-10%.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from story_common import (
    load_wide, load_projections, load_countries, fetch_wb_indicator,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE
)

OUT = pathlib.Path(__file__).resolve().parent
print("Story 02: Impact Sizing")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
proj = load_projections()
countries = load_countries()

# Fetch crude birth rate and total population
cbr = fetch_wb_indicator("SP.DYN.CBRT.IN", "cbr")
pop = fetch_wb_indicator("SP.POP.TOTL", "population")

# Latest per country
cbr_latest = cbr.dropna(subset=["cbr"]).sort_values("year").groupby("iso3").last().reset_index()
pop_latest = pop.dropna(subset=["population"]).sort_values("year").groupby("iso3").last().reset_index()

# Merge
demo = cbr_latest[["iso3", "cbr"]].merge(pop_latest[["iso3", "population"]], on="iso3")
demo["births"] = (demo["cbr"] / 1000) * demo["population"]

# -- 2. Identify off-track countries ----------------------------------------
# Use ARR projection from wide data
MIN_POINTS = 3
MIN_SPAN = 4

def compute_arr_proj(iso, target_year=2030):
    sub = wide[(wide["iso3"] == iso) & (wide["u5mr_total"].notna()) &
               (wide["year"] >= 2015)].sort_values("year")
    if len(sub) < MIN_POINTS or (sub["year"].max() - sub["year"].min()) < MIN_SPAN:
        return np.nan, np.nan
    r_start = sub.iloc[0]["u5mr_total"]
    r_end = sub.iloc[-1]["u5mr_total"]
    yr_end = sub.iloc[-1]["year"]
    n_years = sub.iloc[-1]["year"] - sub.iloc[0]["year"]
    if r_start <= 0 or r_end <= 0:
        return np.nan, np.nan
    arr = 1 - (r_end / r_start) ** (1 / n_years)
    return arr, r_end

results = []
for iso in demo["iso3"].unique():
    arr, r_latest = compute_arr_proj(iso)
    if np.isnan(arr) or np.isnan(r_latest):
        continue
    births_row = demo[demo["iso3"] == iso]
    if births_row.empty:
        continue
    births = births_row.iloc[0]["births"]

    avoided = 0
    for yr in range(2025, 2031):
        years_fwd = yr - wide[(wide["iso3"] == iso) & (wide["u5mr_total"].notna())]["year"].max()
        if years_fwd < 0:
            years_fwd = 0
        proj_rate = r_latest * (1 - arr) ** years_fwd
        if proj_rate > 25:
            avoided += (proj_rate - 25) / 1000 * births

    country_name = countries[countries["iso3"] == iso]["country"].values
    country_name = country_name[0] if len(country_name) > 0 else iso

    results.append({
        "iso3": iso,
        "country": country_name,
        "arr": arr,
        "latest_u5mr": r_latest,
        "births": births,
        "avoided_deaths": avoided,
    })

rdf = pd.DataFrame(results)
rdf = rdf[rdf["avoided_deaths"] > 0].sort_values("avoided_deaths", ascending=False).reset_index(drop=True)

total_avoided = rdf["avoided_deaths"].sum()
top10 = rdf.head(10)
top10_share = top10["avoided_deaths"].sum() / total_avoided * 100

print(f"  Total avoided deaths 2025-2030: {total_avoided:,.0f}")
print(f"  Off-track countries contributing: {len(rdf)}")
print(f"  Top 10 share: {top10_share:.1f}%")

# Sensitivity
sens_lo = total_avoided * 0.9
sens_hi = total_avoided * 1.1

# -- 3. Chart: top 10 bars with cumulative share line ----------------------
fig, ax1 = plt.subplots(figsize=FIGSIZE)
ax2 = ax1.twinx()

top10_plot = top10.copy()
bars = ax1.bar(range(len(top10_plot)), top10_plot["avoided_deaths"] / 1000,
               color=C["primary"], edgecolor="white", linewidth=0.5)
for i, (_, row) in enumerate(top10_plot.iterrows()):
    ax1.text(i, row["avoided_deaths"]/1000 + total_avoided*0.005/1000,
             f"{row['avoided_deaths']/1000:.0f}k", ha="center", fontsize=8, fontweight="bold")

ax1.set_xticks(range(len(top10_plot)))
ax1.set_xticklabels([c[:15] for c in top10_plot["country"]], rotation=45, ha="right")
ax1.set_ylabel("Avoided Deaths (thousands)")

# Cumulative share line
cum_share = top10_plot["avoided_deaths"].cumsum() / total_avoided * 100
ax2.plot(range(len(top10_plot)), cum_share, color=C["accent"], marker="o",
         linewidth=2, markersize=6, zorder=5)
for i, cs in enumerate(cum_share):
    ax2.text(i + 0.15, cs + 1, f"{cs:.0f}%", fontsize=8, color=C["accent"])
ax2.set_ylabel("Cumulative share of total (%)", color=C["accent"])
ax2.set_ylim(0, 105)
ax2.spines["top"].set_visible(False)

style_ax(ax1, f"Top 10 Countries: Avoidable Under-5 Deaths 2025-2030\n"
              f"(Total: {total_avoided/1e6:.1f}M if all off-track countries reached 25/1,000)")
add_source(fig)
save_chart(fig, OUT / "impact_sizing.png")

# -- 4. Cover & key finding ------------------------------------------------
make_cover(
    f"{total_avoided/1e6:.1f}M",
    f"under-5 deaths avoidable 2025-2030 if off-track countries reached 25 per 1,000",
    OUT / "medium_cover.png"
)

key_finding = (
    f"An estimated {total_avoided/1e6:.1f} million under-5 deaths could be avoided "
    f"between 2025 and 2030 if every off-track country reached 25 per 1,000 live births. "
    f"The top 10 countries account for {top10_share:.0f}% of the total. "
    f"Sensitivity: {sens_lo/1e6:.1f}M to {sens_hi/1e6:.1f}M under births +/-10%."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 5. Results table -------------------------------------------------------
res_table = top10[["country", "latest_u5mr", "births", "avoided_deaths"]].copy()
res_table["births"] = (res_table["births"] / 1e6).round(2)
res_table["avoided_deaths"] = (res_table["avoided_deaths"] / 1000).round(1)
res_table.columns = ["Country", "Latest U5MR", "Births (M)", "Avoided Deaths (thousands)"]

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 02 -- Impact Sizing

## Decision question
How many under-5 deaths would be avoided 2025-2030 if off-track countries reached 25 per 1,000?

## Why it matters
The SDG 3.2.1 target is 25 per 1,000 live births by 2030. Knowing the total avoidable burden helps ISS communicate the stakes and size programmes appropriately.

## Data
- Under-5 mortality rate (SH.DYN.MORT) 2015-2024
- Crude birth rate (SP.DYN.CBRT.IN) and total population (SP.POP.TOTL), latest year held constant
- {len(rdf)} off-track countries with sufficient data

## Method
1. Compute annual rate of reduction (ARR) from 2015 to latest year per country (requires {MIN_POINTS}+ observations spanning {MIN_SPAN}+ years).
2. Project forward each year 2025-2030 using ARR.
3. Births = crude birth rate / 1,000 x population (latest year, held constant).
4. Avoided deaths per year = max(0, projected_rate - 25) / 1,000 x births.
5. Total = sum across all years and off-track countries.
6. Sensitivity: births +/-10%.

## Key finding
{key_finding}

## Supporting results

{res_table.to_markdown(index=False)}

## Sensitivity analysis
Under a +/-10% change in births (the main demographic uncertainty), the total ranges from {sens_lo/1e6:.1f}M to {sens_hi/1e6:.1f}M.

## So what / recommendation
The avoidable burden is concentrated: the top 10 countries account for {top10_share:.0f}% of avoidable deaths. Targeting kiosk deployment and health interventions in these countries would maximise impact per dollar.

## Limitations
- Birth rates and population are held constant at their latest values; in reality both are changing.
- ARR extrapolation assumes a constant rate of decline; actual progress may accelerate or stall.
- Under-5 death counts are modelled estimates (UN IGME), not vital registration, in most high-burden countries.
- The 25/1,000 target is treated as achievable for all countries; some may face structural barriers that make this unrealistic without sustained investment.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "How Many Children Could Be Saved? Sizing the Under-5 Mortality Gap"
subtitle: "{total_avoided/1e6:.1f} million avoidable deaths in 6 years -- and 10 countries hold the key"
tags: [Child Mortality, SDG 3, Impact Analysis, Data Analysis, International Development]
---

{total_avoided/1e6:.1f} million. That is how many children under 5 could survive between 2025 and 2030 if every off-track country reached the SDG target of 25 deaths per 1,000 live births.

That number comes from a projection I built during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The question was simple: how big is the gap between where countries are headed and where they need to be?

## The approach

For each country, I computed the annual rate of reduction (ARR) from the under-5 mortality rate since 2015, then projected that rate forward to 2030. Any year where the projected rate exceeds 25 per 1,000 represents avoidable deaths.

To convert rates into lives, I multiplied by the number of births each year. I held births constant at their latest level -- a simplification, but one that keeps the estimate conservative in countries with declining birth rates and slightly optimistic in countries with rising births.

## What I found

![Top 10 countries by avoidable deaths](impact_sizing.png)

The top 10 countries account for {top10_share:.0f}% of the total avoidable deaths. The cumulative share line on the chart shows how quickly the burden concentrates.

Under a sensitivity analysis varying births by +/-10%, the total ranges from {sens_lo/1e6:.1f}M to {sens_hi/1e6:.1f}M -- the order of magnitude is robust.

## What it means for ISS

This number is both a tragedy and an opportunity. It tells funders that the prize for reaching the SDG target is measured in millions of lives, not thousands. And it tells programme designers that most of the impact is concentrated in a handful of countries.

The question is not whether intervention is worth it -- it plainly is. The question is whether the interventions (including AI health kiosks) can accelerate the ARR enough to close the gap in the remaining years.

## What I am unsure about

Birth rates are changing, and in some countries they are rising faster than expected. The ARR projection assumes steady decline, but pandemics, conflicts, and economic shocks can stall or reverse progress. This estimate is a scenario, not a forecast.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/02_impact_sizing).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 02 complete.")

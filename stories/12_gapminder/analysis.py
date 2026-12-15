"""
Story 12 -- Gapminder: x = GDP pc (log), y = U5MR (log), bubble = births,
colour = region, animated by year; target line at 25.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.io as pio
from story_common import (
    load_wide, load_countries, fetch_wb_indicator,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE, BASE
)

OUT = pathlib.Path(__file__).resolve().parent
DOCS_VIZ = BASE / "docs" / "viz"
DOCS_VIZ.mkdir(parents=True, exist_ok=True)
print("Story 12: Gapminder Bubble Chart")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
countries = load_countries()

# Approximate births
wide["births_approx"] = np.where(
    (wide["u5mr_total"] > 0) & (wide["u5_deaths"].notna()),
    wide["u5_deaths"] / (wide["u5mr_total"] / 1000),
    np.nan
)

region_map = countries[~countries["is_aggregate"].astype(bool)][["iso3", "region"]].drop_duplicates()
gdf = wide.dropna(subset=["u5mr_total", "gdp_pc"]).copy()
gdf = gdf[(gdf["u5mr_total"] > 0) & (gdf["gdp_pc"] > 0)].copy()
gdf = gdf.merge(region_map, on="iso3", how="left", suffixes=("", "_meta"))
gdf = gdf.dropna(subset=["region"])
gdf["year"] = gdf["year"].astype(int)

# Cap bubble size for viz
gdf["births_cap"] = gdf["births_approx"].clip(upper=gdf["births_approx"].quantile(0.99))
gdf["births_cap"] = gdf["births_cap"].fillna(gdf["births_cap"].median())

print(f"  Gapminder data: {len(gdf)} rows, {gdf['iso3'].nunique()} countries")

# -- 2. Interactive Plotly animated scatter ---------------------------------
fig_plotly = px.scatter(
    gdf.sort_values("year"),
    x="gdp_pc",
    y="u5mr_total",
    size="births_cap",
    color="region",
    hover_name="country",
    hover_data={"iso3": False, "gdp_pc": ":.0f", "u5mr_total": ":.1f",
                "births_approx": ":.0f", "births_cap": False, "region": False},
    animation_frame="year",
    log_x=True,
    log_y=True,
    size_max=50,
    labels={
        "gdp_pc": "GDP per capita (US$, log)",
        "u5mr_total": "U5MR (per 1,000, log)",
        "births_approx": "Births",
    },
    title="Gapminder: GDP vs Under-5 Mortality (bubble = births, colour = region)",
)

# Add target line at y=25
fig_plotly.add_hline(y=25, line_dash="dash", line_color="red", opacity=0.6,
                     annotation_text="SDG Target = 25")

fig_plotly.update_layout(
    paper_bgcolor="white",
    plot_bgcolor="white",
    font=dict(family="sans-serif"),
    margin=dict(l=60, r=20, t=60, b=60),
    xaxis=dict(gridcolor="#ecf0f1"),
    yaxis=dict(gridcolor="#ecf0f1"),
    sliders=[dict(currentvalue=dict(prefix="Year: "))],
)

html_path = DOCS_VIZ / "12_gapminder.html"
pio.write_html(fig_plotly, str(html_path), include_plotlyjs=True, full_html=True)
print(f"  Saved interactive: {html_path}")

# -- 3. Static PNG: latest year snapshot ------------------------------------
latest_year = gdf["year"].max()
snap = gdf[gdf["year"] == latest_year].copy()

fig, ax = plt.subplots(figsize=FIGSIZE)

region_colors = {
    "Sub-Saharan Africa": C["worsen"],
    "South Asia": C["accent"],
    "East Asia & Pacific": C["male"],
    "Europe & Central Asia": C["improve"],
    "Latin America & Caribbean": "#8e44ad",
    "Middle East & North Africa": "#f39c12",
    "North America": C["primary"],
}

for region in snap["region"].unique():
    sub = snap[snap["region"] == region]
    color = region_colors.get(region, C["grey"])
    ax.scatter(sub["gdp_pc"], sub["u5mr_total"],
               s=np.sqrt(sub["births_cap"]) / 10,
               alpha=0.6, color=color, edgecolors="white", linewidth=0.5,
               label=region[:25])

ax.axhline(25, color=C["worsen"], linewidth=2, linestyle="--", alpha=0.6)
ax.text(ax.get_xlim()[1] * 0.5, 27, "SDG Target = 25", fontsize=9, color=C["worsen"])

ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("GDP per capita (US$, log scale)")
ax.set_ylabel("Under-5 Mortality Rate (per 1,000, log scale)")

# Label a few notable countries
for _, row in snap.nlargest(5, "u5mr_total").iterrows():
    ax.annotate(row["country"][:12], (row["gdp_pc"], row["u5mr_total"]),
                fontsize=7, color=C["dark"])

ax.legend(fontsize=7, loc="upper right", framealpha=0.9)
style_ax(ax, f"GDP vs Under-5 Mortality ({latest_year})\n(bubble size = births)")
add_source(fig)
save_chart(fig, OUT / "gapminder.png")

# -- 4. Key insight ---------------------------------------------------------
n_above_target = (snap["u5mr_total"] > 25).sum()
n_total = len(snap)
key_insight = (
    f"In {latest_year}, {n_above_target} of {n_total} countries remain above the SDG target "
    f"of 25 per 1,000 live births, spanning a wide range of income levels."
)
print(f"\n  KEY INSIGHT: {key_insight}")

# -- 5. Cover ---------------------------------------------------------------
make_cover(
    f"{n_above_target}/{n_total}",
    f"countries still above the SDG 25/1,000 target in {latest_year}",
    OUT / "medium_cover.png"
)

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 12 -- Gapminder Bubble Chart

## What it shows
A Gapminder-style animated scatter: GDP per capita (x, log) vs under-5 mortality rate (y, log), with bubble size proportional to births and colour by region. A horizontal reference line marks the SDG target of 25 per 1,000.

## Design decisions
- **Chart type**: Animated scatter -- shows the income-mortality relationship evolving over time.
- **Log scales**: Both axes are log-scaled because the GDP-mortality relationship is approximately log-linear and the data span orders of magnitude.
- **Bubble size**: Proportional to births (not population), because births are the denominator for mortality rates.
- **Colour**: By World Bank region, matching the project's existing palette.
- **Target line**: Horizontal at 25, the SDG 3.2.1 target. Countries above this line are off track.

## Key insight
{key_insight}

## How to read it
Press play to watch countries move from 2000 to {latest_year}. Most countries drift left-to-right (GDP growth) and downward (mortality decline). Countries stuck in the upper-left quadrant (low income, high mortality) are the ones that need the most help.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/12_gapminder.html)**

## Limitations
- Births are approximated from deaths / (rate / 1,000), not from actual birth records.
- GDP per capita does not capture inequality within countries.
- Log-log scales compress visual differences at the extremes.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "The Gapminder View of Child Mortality: Income, Deaths, and the Stubborn Gap"
subtitle: "An animated bubble chart shows which countries are stuck above the SDG target"
tags: [Data Visualization, Gapminder, Child Mortality, SDG 3, Interactive Charts]
---

{key_insight}

I built this Gapminder-style visualization during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The chart animates over two decades, showing how countries have moved along the income-mortality curve.

## Why this chart

A static scatter of GDP vs mortality is informative but lifeless. Animation reveals trajectories: which countries are racing downward (rapid improvement), which are drifting slowly, and which are stuck. The bubble size adds a third dimension -- births -- that shows where the burden is concentrated.

## Design choices

Both axes are log-scaled because the relationship between income and mortality is approximately log-linear, and the data span orders of magnitude. Without log scales, low-income countries would be crushed into one corner.

The horizontal red line at 25 per 1,000 is the SDG target. Everything above that line is a country that needs to accelerate. The eye naturally tracks whether bubbles are crossing the line or stalling above it.

## How to read it

Press play. Most countries move rightward (income growth) and downward (mortality decline). Countries in the upper-left quadrant -- low income, high mortality -- are the ones where intervention is most needed. Watch for Sub-Saharan African countries (red) that move right but barely move down: income is rising but mortality is not declining proportionally.

**[Open the live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/12_gapminder.html)**

## What I am unsure about

GDP per capita is a crude proxy for the resources available to a health system. Some countries with modest GDP have strong public health infrastructure; others with higher GDP have deeply unequal access. The bubble size (births) is approximated from the ratio of deaths to mortality rates, which introduces circular dependency.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/12_gapminder).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 12 complete.")

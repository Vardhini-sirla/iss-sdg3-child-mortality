"""
Story 14 -- Bump Chart: Regions ranked by U5MR each year, direct labels.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.io as pio
from story_common import (
    load_wide, load_countries,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE, BASE
)

OUT = pathlib.Path(__file__).resolve().parent
DOCS_VIZ = BASE / "docs" / "viz"
DOCS_VIZ.mkdir(parents=True, exist_ok=True)
print("Story 14: Bump Chart")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
countries = load_countries()

df = wide.dropna(subset=["u5mr_total"]).copy()
df = df.dropna(subset=["region"])

# Regional median U5MR per year
region_yr = df.groupby(["year", "region"])["u5mr_total"].median().reset_index()
region_yr.columns = ["year", "region", "median_u5mr"]

# Rank regions per year (1 = highest mortality)
region_yr["rank"] = region_yr.groupby("year")["median_u5mr"].rank(ascending=False).astype(int)

years = sorted(region_yr["year"].unique())
regions = sorted(region_yr["region"].unique())
n_regions = len(regions)

print(f"  Regions: {n_regions}, Years: {years[0]}-{years[-1]}")

# -- 2. Region colours ------------------------------------------------------
region_colors = {
    "Sub-Saharan Africa": C["worsen"],
    "South Asia": C["accent"],
    "East Asia & Pacific": C["male"],
    "Europe & Central Asia": C["improve"],
    "Latin America & Caribbean": "#8e44ad",
    "Middle East & North Africa": "#f39c12",
    "Middle East, North Africa, Afghanistan & Pakistan": "#f39c12",
    "North America": C["primary"],
}

# -- 3. Interactive Plotly bump chart ----------------------------------------
fig_plotly = go.Figure()

for region in regions:
    sub = region_yr[region_yr["region"] == region].sort_values("year")
    color = region_colors.get(region, C["grey"])
    fig_plotly.add_trace(go.Scatter(
        x=sub["year"],
        y=sub["rank"],
        mode="lines+markers",
        name=region[:30],
        line=dict(color=color, width=3),
        marker=dict(size=8, color=color),
        hovertemplate="%{text}<extra></extra>",
        text=[f"{region}<br>Year: {yr}<br>Rank: {r}<br>Median U5MR: {m:.1f}"
              for yr, r, m in zip(sub["year"], sub["rank"], sub["median_u5mr"])],
    ))

fig_plotly.update_layout(
    title="Regional Ranking by Median Under-5 Mortality Rate",
    xaxis_title="Year",
    yaxis=dict(title="Rank (1 = highest mortality)", autorange="reversed",
               dtick=1),
    paper_bgcolor="white",
    plot_bgcolor="white",
    font=dict(family="sans-serif"),
    margin=dict(l=60, r=200, t=50, b=50),
    legend=dict(x=1.02, y=1, font=dict(size=9)),
)

html_path = DOCS_VIZ / "14_bump_chart.html"
pio.write_html(fig_plotly, str(html_path), include_plotlyjs=True, full_html=True)
print(f"  Saved interactive: {html_path}")

# -- 4. Static PNG ----------------------------------------------------------
fig, ax = plt.subplots(figsize=FIGSIZE)

for region in regions:
    sub = region_yr[region_yr["region"] == region].sort_values("year")
    color = region_colors.get(region, C["grey"])
    ax.plot(sub["year"], sub["rank"], color=color, linewidth=3, marker="o",
            markersize=5, zorder=3)
    # Direct label at the end
    if len(sub) > 0:
        last = sub.iloc[-1]
        ax.text(last["year"] + 0.3, last["rank"], region[:25],
                fontsize=7, color=color, fontweight="bold", va="center")
    # Label at the start
    if len(sub) > 0:
        first = sub.iloc[0]
        ax.text(first["year"] - 0.3, first["rank"], region[:25],
                fontsize=7, color=color, fontweight="bold", va="center", ha="right")

ax.set_yticks(range(1, n_regions + 1))
ax.set_ylabel("Rank (1 = highest mortality)")
ax.set_xlabel("Year")
ax.invert_yaxis()
ax.set_xlim(years[0] - 2, years[-1] + 5)

style_ax(ax, "Regional Mortality Rankings Over Time\n(1 = highest median U5MR)")
add_source(fig)
save_chart(fig, OUT / "bump_chart.png")

# -- 5. Key insight ---------------------------------------------------------
# Check for the biggest rank change
rank_changes = []
for region in regions:
    sub = region_yr[region_yr["region"] == region].sort_values("year")
    if len(sub) >= 2:
        r_first = sub.iloc[0]["rank"]
        r_last = sub.iloc[-1]["rank"]
        rank_changes.append({
            "region": region,
            "rank_2000": r_first,
            "rank_latest": r_last,
            "change": abs(r_last - r_first),
        })

rc_df = pd.DataFrame(rank_changes)
biggest = rc_df.loc[rc_df["change"].idxmax()]

# Check who has been #1 throughout
top_region = region_yr[region_yr["rank"] == 1]["region"].mode()
top_region_name = top_region.iloc[0] if len(top_region) > 0 else "Unknown"

key_insight = (
    f"{top_region_name} has held the highest median under-5 mortality throughout 2000-{years[-1]}. "
    f"The largest rank shift was {biggest['region']} ({biggest['change']:.0f} positions)."
)
print(f"\n  KEY INSIGHT: {key_insight}")

make_cover(
    f"#{int(biggest['rank_latest'])}",
    f"{biggest['region']} shifted {biggest['change']:.0f} rank positions since 2000",
    OUT / "medium_cover.png"
)

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 14 -- Bump Chart

## What it shows
A bump chart ranking World Bank regions by their median under-5 mortality rate each year from 2000 to {years[-1]}. Direct labels identify each region.

## Design decisions
- **Chart type**: Bump chart -- designed specifically for ranking changes over time.
- **Metric**: Median U5MR across countries in each region (more robust than mean to outliers).
- **Colour**: Distinct colour per region, matching the project palette.
- **Direct labels**: At both ends of each line, eliminating the need for a separate legend.

## Key insight
{key_insight}

## How to read it
Rank 1 (top) = highest mortality. Lines that stay flat indicate stable rankings; crossovers indicate a rank change. The steeper the slope, the more dramatic the shift.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/14_bump_chart.html)**

## Limitations
- Regions contain very different numbers of countries; a median over 48 Sub-Saharan African countries vs 3 North American countries is not an apples-to-apples comparison.
- Regional boundaries are World Bank definitions; some are heterogeneous (e.g., "Middle East & North Africa" includes very different countries).
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Who Leads and Who Falls Behind: A Regional Mortality Bump Chart"
subtitle: "Tracking which regions rank highest on child mortality from 2000 to {years[-1]}"
tags: [Data Visualization, Bump Chart, Child Mortality, SDG 3, Interactive Charts]
---

{key_insight}

I built this bump chart during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). It is the simplest way to answer a deceptively complex question: how have regional mortality rankings changed over time?

## Why a bump chart

Line charts of absolute rates show that all regions improved. But they do not easily show whether regions are converging, diverging, or trading places. A bump chart strips away the absolute values and focuses on relative position -- who is ahead, who is behind, and who crossed whom.

## Design choices

Each line represents a region, ranked by its median under-5 mortality rate. I used the median rather than the mean to avoid letting a few extreme countries (e.g., Somalia within Sub-Saharan Africa) dominate the regional score.

Colours are distinct per region, and direct labels at both ends of each line eliminate the need for a legend. The result is a chart that can be understood in seconds.

## How to read it

The top of the chart (rank 1) is the worst-performing region. Lines that stay flat indicate stable rankings. Crossovers indicate a rank swap. If you see two lines crossing, it means one region overtook another.

**[Open the live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/14_bump_chart.html)**

## What I am unsure about

Regional medians mask enormous within-region variation. Sub-Saharan Africa includes both Rwanda (a dramatic improver) and Somalia (consistently high). The bump chart tells you about the typical country in each region, not the best or worst.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/14_bump_chart).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 14 complete.")

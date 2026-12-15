"""
Story 11 -- Animated Map: Under-5 mortality by country, year slider 2000-2024.
Fixed colour range, hover with deaths and 2030 status.
Static: small multiples 2000/2010/2020/2024.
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
    load_wide, load_projections, load_countries,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE, BASE
)

OUT = pathlib.Path(__file__).resolve().parent
DOCS_VIZ = BASE / "docs" / "viz"
DOCS_VIZ.mkdir(parents=True, exist_ok=True)
print("Story 11: Animated Map")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
proj = load_projections()
countries = load_countries()

map_df = wide[["iso3", "country", "year", "u5mr_total", "u5_deaths"]].copy()
map_df = map_df.dropna(subset=["u5mr_total"])
map_df["year"] = map_df["year"].astype(int)

# Add 2030 status
status_map = dict(zip(proj["iso3"], proj["status"]))
map_df["status_2030"] = map_df["iso3"].map(status_map).fillna("Unknown")

years = sorted(map_df["year"].unique())
n_countries = map_df["iso3"].nunique()
print(f"  Map data: {len(map_df)} rows, {n_countries} countries, {years[0]}-{years[-1]}")

# -- 2. Interactive Plotly choropleth ---------------------------------------
map_df["deaths_fmt"] = map_df["u5_deaths"].apply(
    lambda x: f"{x:,.0f}" if pd.notna(x) else "n/a"
)

fig_plotly = px.choropleth(
    map_df.sort_values("year"),
    locations="iso3",
    color="u5mr_total",
    hover_name="country",
    hover_data={
        "iso3": False,
        "u5mr_total": ":.1f",
        "u5_deaths": ":.0f",
        "status_2030": True,
        "year": False,
    },
    animation_frame="year",
    color_continuous_scale="YlOrRd",
    range_color=[0, 150],
    labels={
        "u5mr_total": "U5MR (per 1,000)",
        "u5_deaths": "Under-5 Deaths",
        "status_2030": "2030 Status",
    },
    title="Under-5 Mortality Rate by Country (SDG 3.2.1), 2000-2024",
)

fig_plotly.update_layout(
    geo=dict(
        showframe=False, showcoastlines=True, coastlinecolor="#bdc3c7",
        projection_type="natural earth",
        bgcolor="white",
    ),
    paper_bgcolor="white",
    font=dict(family="sans-serif"),
    coloraxis_colorbar=dict(title="U5MR", thickness=15),
    margin=dict(l=10, r=10, t=50, b=10),
    sliders=[dict(currentvalue=dict(prefix="Year: "))],
)

html_path = DOCS_VIZ / "11_animated_map.html"
pio.write_html(fig_plotly, str(html_path), include_plotlyjs=True, full_html=True)
print(f"  Saved interactive: {html_path}")

# -- 3. Static PNG: small multiples 2000/2010/2020/2024 --------------------
panel_years = [2000, 2010, 2020, years[-1]]
panel_years = [y for y in panel_years if y in years]

fig, axes = plt.subplots(2, 2, figsize=FIGSIZE)
axes = axes.flatten()

region_map_df = countries[~countries["is_aggregate"].astype(bool)][["iso3", "region"]].drop_duplicates()

for idx, yr in enumerate(panel_years):
    ax = axes[idx]
    yr_data = wide[wide["year"] == yr].dropna(subset=["u5mr_total"]).copy()
    yr_data = yr_data.merge(region_map_df, on="iso3", how="left", suffixes=("", "_meta"))
    region_col = "region_meta" if "region_meta" in yr_data.columns else "region"
    yr_data = yr_data.dropna(subset=[region_col])
    yr_data["_region"] = yr_data[region_col]

    region_avg = yr_data.groupby("_region")["u5mr_total"].median().sort_values(ascending=True)

    colors = []
    for val in region_avg.values:
        if val > 80:
            colors.append(C["worsen"])
        elif val > 40:
            colors.append(C["accent"])
        elif val > 20:
            colors.append("#f0b27a")
        else:
            colors.append(C["improve"])

    bars = ax.barh(range(len(region_avg)), region_avg.values, color=colors)
    ax.set_yticks(range(len(region_avg)))
    ax.set_yticklabels([r[:25] for r in region_avg.index], fontsize=7)

    for bar, val in zip(bars, region_avg.values):
        ax.text(val + 0.5, bar.get_y() + bar.get_height()/2,
                f"{val:.0f}", va="center", fontsize=7, fontweight="bold")

    n_c = yr_data["iso3"].nunique()
    style_ax(ax, f"{yr} (n={n_c})")
    ax.set_xlim(0, max(region_avg.values) * 1.3 if len(region_avg) > 0 else 150)

fig.suptitle("Under-5 Mortality by Region: 2000, 2010, 2020, Latest\n(Median U5MR per 1,000)",
             fontsize=14, fontweight="bold", y=1.02)
add_source(fig)
fig.tight_layout(rect=[0, 0.03, 1, 0.98])
save_chart(fig, OUT / "animated_map.png")

# -- 4. Key insight ---------------------------------------------------------
if 2000 in years:
    r2000 = map_df[map_df["year"] == 2000]["u5mr_total"].median()
    r_latest = map_df[map_df["year"] == years[-1]]["u5mr_total"].median()
    iso_both = set(map_df[map_df["year"] == 2000]["iso3"]) & set(map_df[map_df["year"] == years[-1]]["iso3"])
    n_improved = sum(1 for iso in iso_both
                     if map_df[(map_df["iso3"] == iso) & (map_df["year"] == years[-1])]["u5mr_total"].iloc[0]
                     < map_df[(map_df["iso3"] == iso) & (map_df["year"] == 2000)]["u5mr_total"].iloc[0])
    pct_improved = n_improved / len(iso_both) * 100 if iso_both else 0
    key_insight = (
        f"The median country U5MR fell from {r2000:.0f} to {r_latest:.0f} per 1,000 "
        f"between 2000 and {years[-1]}; {pct_improved:.0f}% of the {len(iso_both)} countries "
        f"with data in both years improved."
    )
else:
    key_insight = f"By {years[-1]}, {n_countries} countries reported U5MR data."

print(f"\n  KEY INSIGHT: {key_insight}")

# -- 5. Cover ---------------------------------------------------------------
make_cover(
    f"{pct_improved:.0f}%" if 2000 in years else str(n_countries),
    f"of countries improved their U5MR between 2000 and {years[-1]}" if 2000 in years else "countries in the dataset",
    OUT / "medium_cover.png"
)

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 11 -- Animated Map

## What it shows
A choropleth of under-5 mortality rates (SDG 3.2.1) for every reporting country, animated from 2000 to {years[-1]}. Hover reveals U5MR, under-5 deaths, and 2030 on-track status. The static version shows four snapshot years as regional bar charts.

## Design decisions
- **Chart type**: Choropleth map -- geographic patterns (regional clustering, missing data) are invisible in bar charts or tables.
- **Colour**: Sequential YlOrRd with a fixed 0-150 range across all years, so colour meaning is stable over time.
- **Encoding**: Colour encodes U5MR; hover provides deaths and 2030 status without cluttering the map.
- **What I removed**: Country borders are thin and muted; no legend title.
- **Static fallback**: Small-multiples of regional medians rather than a static map.

## Key insight
{key_insight}

## How to read it
Press play or drag the slider to watch the global child mortality landscape evolve. Dark red = high U5MR (>100); pale yellow = low (<20). Grey countries have no data for that year. Hover any country for details.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/11_animated_map.html)**

## Limitations
- Countries without data appear grey, which can be mistaken for low mortality.
- Choropleth area is proportional to land mass, not births -- small high-mortality countries are hard to see.
- The fixed colour range (0-150) compresses variation at the low end.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Mapping Two Decades of Child Mortality: What 196 Countries Look Like in Motion"
subtitle: "An animated choropleth reveals where progress is real and where the burden persists"
tags: [Data Visualization, Choropleth Map, Child Mortality, SDG 3, Interactive Charts]
---

{key_insight}

That is what an animated map of under-5 mortality rates reveals when you press play and watch two decades unfold. I built this visualization during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS).

## Why a map

The first version of this chart was a line chart of regional averages. It was accurate but lifeless. You could see that Sub-Saharan Africa had high mortality and Europe had low mortality, but you could not see the geography -- the clusters of red across West Africa, the sharp improvements in South Asia, the data gaps in conflict zones.

A choropleth brings geography back into the conversation. When a funder asks "where is the problem worst?", a map answers the question before you finish speaking.

## Design choices

The colour scale is sequential (YlOrRd) with a fixed range of 0 to 150 per 1,000 across all years. I tried a narrower range, but it clipped the worst-affected countries in 2000. The range is fixed so that 2020's colours mean the same thing as 2000's.

Hover shows under-5 deaths and 2030 on-track status without cluttering the map. The 2030 status badge gives each country an immediate "so what" -- is this a country where the trajectory is good enough?

## How to read it

Press play or drag the year slider. Dark red means U5MR above 100; pale yellow means below 20. Grey countries have no data for that year.

**[Open the live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/11_animated_map.html)**

Watch for three things: (1) the dramatic improvement in South and East Asia between 2000 and 2015; (2) the persistent red band across Sub-Saharan Africa; (3) the data gaps in conflict-affected states.

## What I am unsure about

Choropleth maps make large countries visually dominant. Russia looks enormous but has low child mortality; Nigeria is smaller on the map but has hundreds of thousands of under-5 deaths. I considered a cartogram but it is harder to read and less familiar.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/11_animated_map).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 11 complete.")

"""
Story 13 -- Progress Dot Plot: Every country's 2000 -> 2024 dumbbell,
grouped by region, sorted, line at 25; off-track in accent.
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
    load_wide, load_projections, load_countries,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE, BASE
)

OUT = pathlib.Path(__file__).resolve().parent
DOCS_VIZ = BASE / "docs" / "viz"
DOCS_VIZ.mkdir(parents=True, exist_ok=True)
print("Story 13: Progress Dot Plot")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
proj = load_projections()
countries = load_countries()

region_map = countries[~countries["is_aggregate"].astype(bool)][["iso3", "region"]].drop_duplicates()
status_map = dict(zip(proj["iso3"], proj["status"]))

# Get 2000 and latest year per country
yr_2000 = wide[wide["year"] == 2000][["iso3", "country", "u5mr_total"]].rename(
    columns={"u5mr_total": "u5mr_2000"})
latest = wide.dropna(subset=["u5mr_total"]).sort_values("year").groupby("iso3").last().reset_index()
latest = latest[["iso3", "country", "year", "u5mr_total"]].rename(
    columns={"u5mr_total": "u5mr_latest", "year": "latest_year"})

ddf = yr_2000.merge(latest, on=["iso3", "country"], how="inner")
ddf = ddf.merge(region_map, on="iso3", how="left")
ddf["status"] = ddf["iso3"].map(status_map).fillna("Unknown")
ddf = ddf.dropna(subset=["region"])

print(f"  Countries with both 2000 and latest: {len(ddf)}")

# -- 2. Interactive Plotly dumbbell -----------------------------------------
# Sort within each region by latest U5MR
ddf = ddf.sort_values(["region", "u5mr_latest"], ascending=[True, False]).reset_index(drop=True)

fig_plotly = go.Figure()

for _, row in ddf.iterrows():
    color = C["worsen"] if row["status"] == "Off track" else C["improve"]
    fig_plotly.add_trace(go.Scatter(
        x=[row["u5mr_2000"], row["u5mr_latest"]],
        y=[row["country"], row["country"]],
        mode="lines+markers",
        line=dict(color=color, width=1.5),
        marker=dict(size=6, color=[C["grey"], color]),
        hoverinfo="text",
        text=[
            f"{row['country']}<br>2000: {row['u5mr_2000']:.1f}<br>Region: {row['region']}",
            f"{row['country']}<br>{row['latest_year']}: {row['u5mr_latest']:.1f}<br>Status: {row['status']}",
        ],
        showlegend=False,
    ))

fig_plotly.add_vline(x=25, line_dash="dash", line_color="red", opacity=0.6,
                     annotation_text="SDG Target = 25")

fig_plotly.update_layout(
    title="Progress: Under-5 Mortality 2000 to Latest Year",
    xaxis_title="U5MR (per 1,000 live births)",
    yaxis=dict(autorange="reversed", tickfont=dict(size=5)),
    height=max(800, len(ddf) * 12),
    paper_bgcolor="white",
    plot_bgcolor="white",
    font=dict(family="sans-serif"),
    margin=dict(l=150, r=20, t=50, b=50),
)

html_path = DOCS_VIZ / "13_progress_dots.html"
pio.write_html(fig_plotly, str(html_path), include_plotlyjs=True, full_html=True)
print(f"  Saved interactive: {html_path}")

# -- 3. Static PNG: by region, top countries --------------------------------
fig, ax = plt.subplots(figsize=(16, 20))

# Show only countries with U5MR > 10 in either year (most interesting)
plot_df = ddf[(ddf["u5mr_2000"] > 10) | (ddf["u5mr_latest"] > 10)].copy()
plot_df = plot_df.sort_values(["region", "u5mr_latest"], ascending=[True, False]).reset_index(drop=True)

# Limit to manageable size
if len(plot_df) > 80:
    plot_df = plot_df.head(80)

y_pos = range(len(plot_df))
prev_region = None
region_dividers = []

for i, (_, row) in enumerate(plot_df.iterrows()):
    if row["region"] != prev_region and prev_region is not None:
        region_dividers.append(i - 0.5)
    prev_region = row["region"]

    color = C["worsen"] if row["status"] == "Off track" else C["improve"]
    ax.plot([row["u5mr_2000"], row["u5mr_latest"]], [i, i], color=C["grey"], linewidth=1)
    ax.scatter(row["u5mr_2000"], i, s=20, color=C["light"], edgecolors=C["primary"],
               linewidth=0.5, zorder=3)
    ax.scatter(row["u5mr_latest"], i, s=25, color=color, edgecolors="white",
               linewidth=0.5, zorder=3)

ax.axvline(25, color=C["worsen"], linewidth=2, linestyle="--", alpha=0.6)

for div in region_dividers:
    ax.axhline(div, color=C["grid"], linewidth=0.5)

ax.set_yticks(list(y_pos))
ax.set_yticklabels([f"{row['country'][:20]}" for _, row in plot_df.iterrows()], fontsize=5)
ax.set_xlabel("U5MR (per 1,000 live births)")
ax.invert_yaxis()

from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C["light"],
           markeredgecolor=C["primary"], markersize=6, label="2000"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C["improve"],
           markersize=6, label="Latest (on track)"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C["worsen"],
           markersize=6, label="Latest (off track)"),
]
ax.legend(handles=legend_elements, loc="lower right", fontsize=8)

style_ax(ax, "Under-5 Mortality Progress: 2000 to Latest Year\n(sorted by region, off-track in red)")
add_source(fig)
save_chart(fig, OUT / "progress_dots.png")

# -- 4. Key insight ---------------------------------------------------------
n_improved = (ddf["u5mr_latest"] < ddf["u5mr_2000"]).sum()
n_offtrack = (ddf["status"] == "Off track").sum()
pct_improved = n_improved / len(ddf) * 100

key_insight = (
    f"{pct_improved:.0f}% of {len(ddf)} countries improved their U5MR since 2000, "
    f"but {n_offtrack} remain off track for the SDG target of 25 per 1,000."
)
print(f"\n  KEY INSIGHT: {key_insight}")

make_cover(
    f"{n_offtrack}",
    f"countries still off track despite improvement since 2000",
    OUT / "medium_cover.png"
)

# -- 5. story.md -----------------------------------------------------------
story_md = f"""# Story 13 -- Progress Dot Plot

## What it shows
A dumbbell chart showing every country's under-5 mortality rate in 2000 and the latest year, grouped by region, sorted by latest U5MR. Off-track countries are highlighted in red; a vertical line marks the SDG target of 25.

## Design decisions
- **Chart type**: Dumbbell / dot plot -- shows magnitude of change per country while enabling cross-country comparison.
- **Grouping**: By World Bank region, so regional patterns are visible.
- **Colour**: Green for on-track, red for off-track countries. Grey dots for the 2000 baseline.
- **Target line**: Vertical at 25 per 1,000. Countries whose latest dot is to the right are still above target.

## Key insight
{key_insight}

## How to read it
Each row is a country. The left dot (grey/blue) is the 2000 U5MR; the right dot is the latest year. The line connecting them shows progress. If the right dot is red, the country is off track for 2030.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/13_progress_dots.html)**

## Limitations
- Countries missing 2000 data are excluded.
- Dumbbell length represents absolute change, not percentage change; large drops from a high baseline may still leave a country far from the target.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 6. article.md ---------------------------------------------------------
article_md = f"""---
title: "Every Country's Child Mortality Progress in One Chart"
subtitle: "A dumbbell plot of 2000 vs today reveals who is on track -- and who is not"
tags: [Data Visualization, Dumbbell Chart, Child Mortality, SDG 3, Interactive Charts]
---

{key_insight}

I built this chart during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). It is one of the simplest and most informative visualizations in this project: one row per country, two dots showing where they started and where they are now.

## Why a dumbbell

A dumbbell chart answers two questions at once: how much did each country improve, and are they above or below the target? Bar charts can show one or the other, but dumbbells show both simultaneously.

## Design choices

Countries are grouped by region and sorted by their latest U5MR within each group. Off-track countries get red dots; on-track get green. The vertical dashed line at 25 per 1,000 is the SDG target -- everything to the right of that line needs further progress.

## How to read it

Look for long horizontal lines (big improvements) and short ones (stalled progress). Countries with red endpoints that sit far to the right of the 25-line are the highest-priority cases.

**[Open the live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/13_progress_dots.html)**

## What I am unsure about

The chart excludes countries without 2000 data, which may bias toward countries with better monitoring. Absolute change can be misleading: a country that dropped from 200 to 100 has made huge progress but is still far from the target. Percentage change would tell a different story.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/13_progress_dots).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 13 complete.")

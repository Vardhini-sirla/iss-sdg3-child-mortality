"""
Story 15 -- Where Children Die: Waffle/isotype of share of global under-5
deaths by region, 2000 vs 2024 (100 squares each).
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import plotly.graph_objects as go
import plotly.io as pio
from story_common import (
    load_wide, load_countries,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE, BASE
)

OUT = pathlib.Path(__file__).resolve().parent
DOCS_VIZ = BASE / "docs" / "viz"
DOCS_VIZ.mkdir(parents=True, exist_ok=True)
print("Story 15: Where Children Die")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
countries = load_countries()

df = wide.dropna(subset=["u5_deaths"]).copy()
df = df.dropna(subset=["region"])

# -- 2. Regional shares for 2000 and latest --------------------------------
latest_year = df["year"].max()

def region_shares(year):
    sub = df[df["year"] == year]
    totals = sub.groupby("region")["u5_deaths"].sum().sort_values(ascending=False)
    global_total = totals.sum()
    shares = (totals / global_total * 100).round(1)
    return shares, global_total

shares_2000, total_2000 = region_shares(2000)
shares_latest, total_latest = region_shares(latest_year)

print(f"  2000: {total_2000/1e6:.1f}M total deaths")
print(f"  {latest_year}: {total_latest/1e6:.1f}M total deaths")
print(f"\n  2000 shares:\n{shares_2000}")
print(f"\n  {latest_year} shares:\n{shares_latest}")

# -- 3. Region colours ------------------------------------------------------
region_colors = {
    "Sub-Saharan Africa": "#c0392b",
    "South Asia": "#e67e22",
    "East Asia & Pacific": "#2471a3",
    "Europe & Central Asia": "#27ae60",
    "Latin America & Caribbean": "#8e44ad",
    "Middle East & North Africa": "#f39c12",
    "Middle East, North Africa, Afghanistan & Pakistan": "#f39c12",
    "North America": "#1b4f72",
}

# -- 4. Waffle chart (static) -----------------------------------------------
def make_waffle(ax, shares, title, total_deaths):
    """Draw a 10x10 waffle chart from regional share percentages."""
    # Round shares to integers summing to 100
    regions = shares.index.tolist()
    raw = shares.values
    int_shares = np.floor(raw).astype(int)
    remainder = raw - int_shares
    deficit = 100 - int_shares.sum()
    # Distribute deficit to regions with largest remainders
    for _ in range(int(deficit)):
        idx = np.argmax(remainder)
        int_shares[idx] += 1
        remainder[idx] = 0

    # Build 100-cell grid
    cells = []
    for i, region in enumerate(regions):
        cells.extend([region] * int_shares[i])
    # Pad or trim to exactly 100
    while len(cells) < 100:
        cells.append(regions[-1])
    cells = cells[:100]

    for idx, region in enumerate(cells):
        row = idx // 10
        col = idx % 10
        color = region_colors.get(region, C["grey"])
        rect = mpatches.FancyBboxPatch(
            (col * 1.1, (9 - row) * 1.1), 0.9, 0.9,
            boxstyle="round,pad=0.05",
            facecolor=color, edgecolor="white", linewidth=0.5
        )
        ax.add_patch(rect)

    ax.set_xlim(-0.5, 11.5)
    ax.set_ylim(-0.5, 11)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{title}\n({total_deaths/1e6:.1f}M deaths)", fontsize=12, fontweight="bold")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIGSIZE)
make_waffle(ax1, shares_2000, "2000", total_2000)
make_waffle(ax2, shares_latest, str(latest_year), total_latest)

# Legend
legend_patches = [mpatches.Patch(facecolor=region_colors.get(r, C["grey"]),
                                  edgecolor="white", label=f"{r[:25]} ({shares_latest.get(r, 0):.0f}%)")
                  for r in shares_latest.index]
fig.legend(handles=legend_patches, loc="lower center", ncol=3, fontsize=8,
           framealpha=0.9, bbox_to_anchor=(0.5, -0.02))

fig.suptitle("Where Children Die: Regional Share of Global Under-5 Deaths\n(each square = 1% of total)",
             fontsize=14, fontweight="bold", y=1.02)
add_source(fig)
fig.tight_layout(rect=[0, 0.08, 1, 0.98])
save_chart(fig, OUT / "where_children_die.png")

# -- 5. Interactive (simple bar comparison) ----------------------------------
fig_plotly = go.Figure()

for shares, yr_label in [(shares_2000, "2000"), (shares_latest, str(latest_year))]:
    fig_plotly.add_trace(go.Bar(
        y=[r[:25] for r in shares.index],
        x=shares.values,
        name=yr_label,
        orientation="h",
        marker_color=[region_colors.get(r, C["grey"]) for r in shares.index],
        opacity=0.8 if yr_label == "2000" else 1.0,
        text=[f"{v:.1f}%" for v in shares.values],
        textposition="auto",
    ))

fig_plotly.update_layout(
    title=f"Regional Share of Global Under-5 Deaths: 2000 vs {latest_year}",
    xaxis_title="Share of global under-5 deaths (%)",
    barmode="group",
    paper_bgcolor="white",
    plot_bgcolor="white",
    font=dict(family="sans-serif"),
    margin=dict(l=200, r=20, t=50, b=50),
)

html_path = DOCS_VIZ / "15_where_children_die.html"
pio.write_html(fig_plotly, str(html_path), include_plotlyjs=True, full_html=True)
print(f"  Saved interactive: {html_path}")

# -- 6. Key insight ---------------------------------------------------------
ssa_2000 = shares_2000.get("Sub-Saharan Africa", 0)
ssa_latest = shares_latest.get("Sub-Saharan Africa", 0)

key_insight = (
    f"Sub-Saharan Africa's share of global under-5 deaths rose from {ssa_2000:.0f}% "
    f"in 2000 to {ssa_latest:.0f}% in {latest_year}, even as the total fell from "
    f"{total_2000/1e6:.1f}M to {total_latest/1e6:.1f}M."
)
print(f"\n  KEY INSIGHT: {key_insight}")

make_cover(
    f"{ssa_latest:.0f}%",
    f"of under-5 deaths are now in Sub-Saharan Africa (up from {ssa_2000:.0f}% in 2000)",
    OUT / "medium_cover.png"
)

# -- 7. story.md -----------------------------------------------------------
story_md = f"""# Story 15 -- Where Children Die

## What it shows
A waffle chart (100 squares = 100% of global under-5 deaths) showing each region's share in 2000 and {latest_year}. Each square represents 1% of the global total.

## Design decisions
- **Chart type**: Waffle / isotype chart -- makes percentages tangible by mapping them to discrete visual units.
- **Side by side**: 2000 and {latest_year} panels allow direct comparison of how the regional distribution shifted.
- **Colour**: One distinct colour per region, consistent across both panels.
- **What I removed**: Numbers are in the legend, not on each square, to avoid clutter.

## Key insight
{key_insight}

## How to read it
Count the squares in each colour. Each square is 1% of global under-5 deaths for that year. The total grid size is the same (100 squares) even though the absolute number of deaths dropped dramatically -- the chart shows *share*, not *level*.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/15_where_children_die.html)**

## Limitations
- Waffle charts sacrifice precision for legibility; small regions may be under-represented by rounding.
- The "where" is regional, not subnational; within Sub-Saharan Africa, the burden is concentrated in a handful of countries.
- Equal-area squares can mislead if viewers interpret area as proportional to absolute deaths rather than share.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 8. article.md ---------------------------------------------------------
article_md = f"""---
title: "Where Children Die: A Shifting Map of Global Under-5 Mortality"
subtitle: "A waffle chart shows how Sub-Saharan Africa's share rose even as total deaths fell"
tags: [Data Visualization, Waffle Chart, Child Mortality, SDG 3, Interactive Charts]
---

{key_insight}

That paradox -- progress in absolute terms, regression in relative terms -- is what this waffle chart makes visible. I built it during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS).

## Why a waffle

A pie chart could show the same percentages, but a waffle chart makes them countable. Each of the 100 squares represents 1% of global under-5 deaths. When you see the red squares multiply from one panel to the next, the shift in burden is unmistakable.

## Design choices

I placed 2000 and {latest_year} side by side with the same colour scheme. The total number of deaths is noted in the subtitle of each panel to remind the viewer that the absolute burden fell -- this chart shows share, not level.

## The story in the squares

In 2000, Sub-Saharan Africa accounted for about {ssa_2000:.0f} of the 100 squares. By {latest_year}, it occupied {ssa_latest:.0f}. Meanwhile, South Asia shrank substantially, reflecting rapid improvements in countries like India and Bangladesh.

This is not because Africa got worse in absolute terms -- under-5 mortality fell across the continent. But it fell faster everywhere else.

## What it means for ISS

If ISS wants to maximise the number of children's lives saved, the data point to Sub-Saharan Africa. The region now accounts for the majority of the global burden, and its share is growing even as the total shrinks. Kiosk deployment, training, and partnerships should be concentrated where the need is greatest.

## What I am unsure about

Regional aggregates hide enormous within-region variation. Within Sub-Saharan Africa, Nigeria and the Democratic Republic of Congo together account for a large fraction of the burden. The waffle chart does not show this concentration.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/15_where_children_die).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 15 complete.")

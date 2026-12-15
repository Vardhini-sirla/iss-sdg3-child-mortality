"""
Story 06 -- Targeting: Should kiosks focus on newborns or older children?
Neonatal share = NMR / U5MR, world, by region and by income group, 2000 vs 2024.
Chart: dumbbell by region.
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
print("Story 06: Targeting (Neonatal vs Post-Neonatal)")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
countries = load_countries()
nmr = fetch_wb_indicator("SH.DYN.NMRT", "nmr")

# Merge NMR into wide
nmr_yr = nmr.dropna(subset=["nmr"])
wide_nmr = wide.merge(nmr_yr[["iso3", "year", "nmr"]], on=["iso3", "year"], how="left")

# Neonatal share
wide_nmr["neo_share"] = np.where(
    (wide_nmr["u5mr_total"].notna()) & (wide_nmr["nmr"].notna()) & (wide_nmr["u5mr_total"] > 0),
    wide_nmr["nmr"] / wide_nmr["u5mr_total"] * 100,
    np.nan
)

# Region/income mapping
region_map = countries[~countries["is_aggregate"].astype(bool)][["iso3", "region", "income_level"]].drop_duplicates()
wide_nmr = wide_nmr.merge(region_map[["iso3", "region", "income_level"]], on="iso3", how="left", suffixes=("", "_meta"))

# -- 2. World-level comparison 2000 vs latest ------------------------------
yr_start = 2000
yr_end = wide_nmr["year"].max()

# Use available data closest to target years
def closest_year(df, target, window=2):
    yrs = df["year"].unique()
    candidates = [y for y in yrs if abs(y - target) <= window]
    if not candidates:
        return target
    return min(candidates, key=lambda y: abs(y - target))

# Global medians
global_start = wide_nmr[(wide_nmr["year"] == yr_start) & wide_nmr["neo_share"].notna()]["neo_share"].median()
global_end = wide_nmr[(wide_nmr["year"] == yr_end) & wide_nmr["neo_share"].notna()]["neo_share"].median()

print(f"  Global median neonatal share: {global_start:.1f}% ({yr_start}) -> {global_end:.1f}% ({yr_end})")

# -- 3. By region -----------------------------------------------------------
regions = wide_nmr["region"].dropna().unique()
region_data = []
for reg in sorted(regions):
    for yr_label, yr in [("start", yr_start), ("end", yr_end)]:
        sub = wide_nmr[(wide_nmr["region"] == reg) & (wide_nmr["year"] == yr) & wide_nmr["neo_share"].notna()]
        if len(sub) > 0:
            region_data.append({
                "region": reg, "period": yr_label, "year": yr,
                "median_neo_share": sub["neo_share"].median(),
                "n": len(sub),
            })
rdf = pd.DataFrame(region_data)

# By income group
income_data = []
for inc in sorted(wide_nmr["income_level"].dropna().unique()):
    for yr_label, yr in [("start", yr_start), ("end", yr_end)]:
        sub = wide_nmr[(wide_nmr["income_level"] == inc) & (wide_nmr["year"] == yr) & wide_nmr["neo_share"].notna()]
        if len(sub) > 0:
            income_data.append({
                "group": inc, "period": yr_label, "year": yr,
                "median_neo_share": sub["neo_share"].median(),
                "n": len(sub),
            })
idf = pd.DataFrame(income_data)

# -- 4. Dumbbell chart by region -------------------------------------------
fig, ax = plt.subplots(figsize=FIGSIZE)

# Pivot region data
rdf_pivot = rdf.pivot(index="region", columns="period", values="median_neo_share").dropna()
rdf_pivot = rdf_pivot.sort_values("end", ascending=True)

y_pos = range(len(rdf_pivot))
for i, (reg, row) in enumerate(rdf_pivot.iterrows()):
    # Line connecting start and end
    ax.plot([row["start"], row["end"]], [i, i], color=C["grey"], linewidth=2, zorder=1)
    # Start dot (2000)
    ax.scatter(row["start"], i, s=80, color=C["light"], edgecolors=C["primary"],
               linewidth=1.5, zorder=3, label=f"{yr_start}" if i == 0 else "")
    # End dot (latest)
    ax.scatter(row["end"], i, s=80, color=C["accent"], edgecolors="white",
               linewidth=1, zorder=3, label=f"{yr_end}" if i == 0 else "")
    # Labels
    ax.text(row["start"] - 0.8, i, f"{row['start']:.0f}%", ha="right", fontsize=8,
            color=C["primary"])
    ax.text(row["end"] + 0.8, i, f"{row['end']:.0f}%", ha="left", fontsize=8,
            color=C["accent"], fontweight="bold")

ax.set_yticks(list(y_pos))
ax.set_yticklabels([r[:35] for r in rdf_pivot.index], fontsize=9)
ax.set_xlabel("Neonatal share of under-5 mortality (%)")
ax.legend(loc="lower right", fontsize=10)

style_ax(ax, f"Neonatal Share of Under-5 Deaths by Region\n"
             f"({yr_start} vs {yr_end}: higher = more neonatal-concentrated)")
add_source(fig)
save_chart(fig, OUT / "targeting.png")

# -- 5. Cover & key finding ------------------------------------------------
make_cover(
    f"{global_end:.0f}%",
    f"of under-5 deaths are now neonatal (up from {global_start:.0f}% in {yr_start})",
    OUT / "medium_cover.png"
)

key_finding = (
    f"The global median neonatal share of under-5 deaths rose from {global_start:.1f}% "
    f"in {yr_start} to {global_end:.1f}% in {yr_end}. As post-neonatal causes (diarrhoea, "
    f"malaria, pneumonia) are controlled, the first 28 days of life become the dominant "
    f"battleground for child survival."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 06 -- Targeting

## Decision question
Should kiosks focus on newborns or older children?

## Why it matters
If the neonatal period accounts for a rising share of under-5 deaths, kiosks should prioritise services that address the first 28 days of life: prenatal screening, safe delivery referrals, and newborn danger-sign detection.

## Data
- Under-5 mortality rate (SH.DYN.MORT) and neonatal mortality rate (SH.DYN.NMRT), {yr_start}-{yr_end}
- Neonatal share = NMR / U5MR * 100
- Computed at world, region, and income-group levels

## Method
Compare median neonatal share across countries in {yr_start} and {yr_end}, by region and income group. A rising share means post-neonatal deaths are declining faster than neonatal deaths.

## Key finding
{key_finding}

## Regional patterns
Regions with the highest neonatal share in {yr_end} are those where post-neonatal causes have been most successfully addressed. Regions with lower shares still face high burdens from infectious disease (malaria, diarrhoea) in the 1-59 month window.

## So what / recommendation
Kiosks in regions with high neonatal share should prioritise prenatal care, safe-delivery referral, and newborn screening. In regions where the share is lower (e.g., Sub-Saharan Africa), kiosks should maintain focus on infectious-disease triage alongside neonatal services.

## Limitations
- NMR and U5MR are both modelled estimates; their ratio inherits the uncertainties of both.
- Neonatal share can rise even if neonatal mortality is falling, simply because post-neonatal mortality is falling faster.
- Within-country variation (urban vs rural, wealth quintiles) is not captured.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Newborns or Older Children? Where Kiosks Should Focus"
subtitle: "The neonatal share of under-5 deaths is rising, reshaping where health interventions matter most"
tags: [Child Mortality, SDG 3, Neonatal Health, Data Analysis, International Development]
---

As countries get better at preventing children from dying of diarrhoea, malaria, and pneumonia, a different challenge comes into focus: the first 28 days of life.

I explored this shift during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The question was practical: if ISS deploys AI health kiosks, should they prioritise newborn-focused services or continue targeting older children?

## The numbers

The global median neonatal share of under-5 deaths rose from {global_start:.1f}% in {yr_start} to {global_end:.1f}% in {yr_end}. This does not mean more newborns are dying -- it means post-neonatal deaths are falling faster, leaving the neonatal period as the dominant risk window.

## Regional variation

![Dumbbell chart by region](targeting.png)

The dumbbell chart shows how the neonatal share changed from {yr_start} to {yr_end} in each region. Regions that made the most progress on post-neonatal causes (immunization, water and sanitation, malaria control) now have the highest neonatal shares.

Sub-Saharan Africa still has a relatively lower neonatal share -- not because neonatal care is better, but because infectious diseases in the 1-59 month window remain a large killer.

## What it means for kiosks

The answer is not either/or -- it depends on context. In regions with high neonatal share, kiosks should prioritise prenatal screening, safe-delivery referral, and newborn danger-sign detection. In Sub-Saharan Africa, kiosks still need infectious-disease triage (fever, diarrhoea, respiratory symptoms) alongside neonatal services.

The data suggest a staged approach: start with the services that match the local mortality profile, and shift emphasis as the profile evolves.

## What I am unsure about

Both NMR and U5MR are modelled estimates, so their ratio inherits the uncertainties of both. Within-country variation (urban vs rural, wealth quintiles) may be as large as between-country variation, and kiosk placement should ultimately be informed by local data.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/06_targeting).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 06 complete.")

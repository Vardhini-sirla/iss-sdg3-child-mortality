"""
Story 10 -- Vaccination Shock: Did COVID disrupt childhood vaccination,
and has it recovered?
DTP3 and measles (SH.IMM.MEAS) 2019, 2021, 2023, balanced sample.
Share of countries back to 2019 levels; which off-track countries are still below.
Chart: dumbbell or slope chart.

NOTE: Only sovereign countries are included (World Bank aggregates — regions,
income groups, "World" — are excluded via country metadata).
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from story_common import (
    load_projections, load_countries, fetch_wb_indicator,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE
)

OUT = pathlib.Path(__file__).resolve().parent
print("Story 10: Vaccination Shock")

# -- 1. Load data -----------------------------------------------------------
countries = load_countries()
proj = load_projections()

# Country-only iso3 set (exclude all World Bank aggregates)
country_isos = set(countries[~countries["is_aggregate"].astype(bool)]["iso3"])
n_excluded = len(countries[countries["is_aggregate"].astype(bool)])
print(f"  Excluding {n_excluded} World Bank aggregates (regions, income groups, World)")

dtp3 = fetch_wb_indicator("SH.IMM.IDPT", "dtp3")
measles = fetch_wb_indicator("SH.IMM.MEAS", "measles")

# Filter to countries only
dtp3 = dtp3[dtp3["iso3"].isin(country_isos)].copy()
measles = measles[measles["iso3"].isin(country_isos)].copy()

# Off-track countries
off_track_isos = set(proj[proj["status"] == "Off track"]["iso3"])

# -- 2. Build balanced panels -----------------------------------------------
target_years = [2019, 2021, 2023]

def build_balanced(indicator_df, col_name):
    df = indicator_df.dropna(subset=[col_name])
    df = df[df["year"].isin(target_years)]
    # Balanced: countries present in all 3 years
    counts = df.groupby("iso3")["year"].nunique()
    balanced_isos = counts[counts == len(target_years)].index
    return df[df["iso3"].isin(balanced_isos)].copy()

dtp3_bal = build_balanced(dtp3, "dtp3")
meas_bal = build_balanced(measles, "measles")

n_dtp3 = dtp3_bal["iso3"].nunique()
n_meas = meas_bal["iso3"].nunique()
print(f"  Balanced panel (countries only): DTP3 = {n_dtp3} countries, Measles = {n_meas} countries")

# -- 3. Recovery analysis ---------------------------------------------------
def recovery_stats(df, col):
    """Compare 2019 vs 2021 (drop) and 2019 vs 2023 (recovery)."""
    pivot = df.pivot_table(index="iso3", columns="year", values=col)
    pivot.columns = [f"y{int(c)}" for c in pivot.columns]

    pivot["drop_2021"] = pivot["y2021"] - pivot["y2019"]
    pivot["change_2023"] = pivot["y2023"] - pivot["y2019"]
    pivot["recovered"] = pivot["y2023"] >= pivot["y2019"]

    n_dropped = (pivot["drop_2021"] < 0).sum()
    median_drop = pivot["drop_2021"].median()
    n_recovered = pivot["recovered"].sum()
    pct_recovered = n_recovered / len(pivot) * 100
    still_below = pivot[~pivot["recovered"]].copy()
    still_below["deficit"] = pivot["y2023"] - pivot["y2019"]

    return {
        "pivot": pivot,
        "n": len(pivot),
        "n_dropped_2021": n_dropped,
        "median_drop_2021": median_drop,
        "n_recovered_2023": n_recovered,
        "pct_recovered_2023": pct_recovered,
        "still_below": still_below,
    }

dtp3_stats = recovery_stats(dtp3_bal, "dtp3")
meas_stats = recovery_stats(meas_bal, "measles")

print(f"\n  DTP3: {dtp3_stats['n_dropped_2021']}/{dtp3_stats['n']} countries dropped by 2021; "
      f"{dtp3_stats['pct_recovered_2023']:.0f}% recovered by 2023")
print(f"  Measles: {meas_stats['n_dropped_2021']}/{meas_stats['n']} countries dropped by 2021; "
      f"{meas_stats['pct_recovered_2023']:.0f}% recovered by 2023")

# Off-track countries still below
dtp3_still_below = dtp3_stats["still_below"]
dtp3_still_below_offtrack = dtp3_still_below[dtp3_still_below.index.isin(off_track_isos)]

meas_still_below = meas_stats["still_below"]
meas_still_below_offtrack = meas_still_below[meas_still_below.index.isin(off_track_isos)]

n_offtrack_dtp3_below = len(dtp3_still_below_offtrack)
n_offtrack_meas_below = len(meas_still_below_offtrack)

print(f"  Off-track countries still below 2019 DTP3: {n_offtrack_dtp3_below}")
print(f"  Off-track countries still below 2019 measles: {n_offtrack_meas_below}")

# -- 4. Chart: dumbbell / slope chart ---------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIGSIZE, sharey=False)

def dumbbell_panel(ax, pivot, title, col_prefix="y"):
    """Dumbbell: 2019 -> 2021 -> 2023."""
    # Sort by 2023 value
    pivot = pivot.sort_values(f"{col_prefix}2023", ascending=True)
    # Only show countries that dropped by 2021 (most interesting)
    dropped = pivot[pivot["drop_2021"] < -2].tail(25)  # Top 25 biggest drops
    if len(dropped) == 0:
        dropped = pivot.tail(25)

    # Map iso3 to country names
    name_map = dict(zip(countries["iso3"], countries["country"]))

    for i, (iso, row) in enumerate(dropped.iterrows()):
        name = name_map.get(iso, iso)[:18]
        # Line
        vals = [row[f"{col_prefix}2019"], row[f"{col_prefix}2021"], row[f"{col_prefix}2023"]]
        ax.plot([vals[0], vals[2]], [i, i], color=C["grey"], linewidth=1.5, zorder=1)
        # 2019 dot
        ax.scatter(vals[0], i, s=40, color=C["primary"], zorder=3, edgecolors="white")
        # 2021 dot (trough)
        ax.scatter(vals[1], i, s=30, color=C["worsen"], zorder=3, marker="x")
        # 2023 dot
        recovered = vals[2] >= vals[0]
        ax.scatter(vals[2], i, s=40, color=C["improve"] if recovered else C["accent"],
                   zorder=3, edgecolors="white")
        ax.text(-2, i, name, ha="right", fontsize=6, va="center")

    style_ax(ax, title)
    ax.set_xlabel("Coverage (%)")
    ax.set_yticks([])

dumbbell_panel(ax1, dtp3_stats["pivot"], f"DTP3 Coverage: 2019-2021-2023\n(n={dtp3_stats['n']} countries)")
dumbbell_panel(ax2, meas_stats["pivot"], f"Measles Coverage: 2019-2021-2023\n(n={meas_stats['n']} countries)")

# Legend
from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C["primary"], markersize=8, label="2019"),
    Line2D([0], [0], marker="x", color=C["worsen"], markersize=8, label="2021 (trough)", linestyle="None"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C["improve"], markersize=8, label="2023 (recovered)"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor=C["accent"], markersize=8, label="2023 (not recovered)"),
]
fig.legend(handles=legend_elements, loc="lower center", ncol=4, fontsize=9)

fig.suptitle("COVID Vaccination Shock and Recovery (countries only)", fontsize=16, fontweight="bold", y=1.02)
add_source(fig)
fig.tight_layout(rect=[0, 0.06, 1, 0.98])
save_chart(fig, OUT / "vaccination_shock.png")

# -- 5. Cover & key finding ------------------------------------------------
make_cover(
    f"{dtp3_stats['pct_recovered_2023']:.0f}%",
    f"of {dtp3_stats['n']} countries recovered DTP3 coverage to pre-COVID levels by 2023",
    OUT / "medium_cover.png"
)

key_finding = (
    f"COVID disrupted childhood vaccination in countries worldwide: "
    f"{dtp3_stats['n_dropped_2021']}/{dtp3_stats['n']} countries saw DTP3 coverage drop by 2021 "
    f"(World Bank aggregates excluded — counts reflect sovereign countries only). "
    f"By 2023, {dtp3_stats['pct_recovered_2023']:.0f}% had recovered to 2019 levels. "
    f"For measles, {meas_stats['pct_recovered_2023']:.0f}% recovered. "
    f"{n_offtrack_dtp3_below} off-track countries (for SDG 3.2.1) remain below 2019 DTP3 levels."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 10 -- Vaccination Shock

## Decision question
Did COVID disrupt childhood vaccination, and has it recovered?

## Why it matters
Vaccination is one of the most cost-effective child survival interventions. If COVID disrupted coverage and recovery is incomplete, the mortality gains of the past decade are at risk -- especially in countries already off track for SDG 3.2.1.

## Data
- DTP3 coverage (SH.IMM.IDPT): {dtp3_stats['n']} countries in balanced panel (2019, 2021, 2023)
- Measles 1st dose (SH.IMM.MEAS): {meas_stats['n']} countries in balanced panel
- Off-track countries from SDG 3.2.1 projections
- **Note:** {n_excluded} World Bank aggregates (regions, income groups, "World") were excluded using country metadata; all counts reflect sovereign countries only.

## Method
1. Exclude all World Bank aggregates (region/income-group/world rows) using the `is_aggregate` flag in country metadata.
2. Build balanced panels: countries with data in all three target years (2019, 2021, 2023).
3. Compare 2021 to 2019 (the drop) and 2023 to 2019 (recovery).
4. A country has "recovered" if its 2023 coverage >= 2019 coverage.
5. Cross-reference with off-track countries for SDG 3.2.1.

## Key finding
{key_finding}

## Recovery summary

| Vaccine | Balanced n (countries) | Dropped by 2021 | Recovered by 2023 | Still below |
|---------|------------------------|------------------|-------------------|-------------|
| DTP3 | {dtp3_stats['n']} | {dtp3_stats['n_dropped_2021']} | {dtp3_stats['pct_recovered_2023']:.0f}% | {len(dtp3_stats['still_below'])} |
| Measles | {meas_stats['n']} | {meas_stats['n_dropped_2021']} | {meas_stats['pct_recovered_2023']:.0f}% | {len(meas_stats['still_below'])} |

## Off-track countries still below 2019 vaccination levels
- DTP3: {n_offtrack_dtp3_below} off-track countries remain below
- Measles: {n_offtrack_meas_below} off-track countries remain below

## So what / recommendation
Countries that are both off track on child mortality and have not recovered pre-COVID vaccination levels represent a double jeopardy. Kiosks in these countries should include vaccination reminders, tracking, and referral as a core service.

## Limitations
- Balanced panels exclude countries missing any of the three target years, which may bias toward better-reporting countries.
- Coverage rates are administrative estimates that can overcount (denominator issues) or undercount (missed campaigns).
- The 2023 endpoint may not reflect the latest situation; some countries may have recovered since.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Did COVID Break Childhood Vaccination? And Has It Recovered?"
subtitle: "A balanced-panel analysis of DTP3 and measles coverage across {dtp3_stats['n']} countries"
tags: [Child Mortality, SDG 3, Vaccination, COVID-19, International Development]
---

When COVID-19 hit, health systems pivoted to pandemic response. Routine childhood vaccination -- the kind that prevents diphtheria, pertussis, tetanus, and measles -- took a back seat. The question now is whether the damage has been repaired.

I analysed this during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS), using three snapshot years: 2019 (pre-COVID baseline), 2021 (expected trough), and 2023 (latest available). All counts below reflect sovereign countries only -- World Bank aggregates (regions, income groups, "World") are excluded.

## The drop

Of {dtp3_stats['n']} countries in the balanced DTP3 panel, {dtp3_stats['n_dropped_2021']} saw coverage fall between 2019 and 2021. For measles, {meas_stats['n_dropped_2021']} out of {meas_stats['n']} dropped.

## The recovery

By 2023, {dtp3_stats['pct_recovered_2023']:.0f}% of countries had recovered their DTP3 coverage to at least the 2019 level. For measles, the recovery rate was {meas_stats['pct_recovered_2023']:.0f}%.

![Vaccination shock and recovery](vaccination_shock.png)

The dumbbell chart shows the trajectory for the countries with the largest drops. Blue dots mark 2019 levels; red X marks the 2021 trough; green dots mark 2023 recovery, orange where recovery is incomplete.

## The double jeopardy

{n_offtrack_dtp3_below} countries that are off track for the SDG 3.2.1 child mortality target also remain below their 2019 DTP3 coverage. These countries face a double challenge: rising mortality risk compounded by weakened immunization.

## What it means for kiosks

Kiosks deployed in these double-jeopardy countries should include vaccination tracking and reminder systems as a core function. The data suggest that recovery is not automatic -- it requires deliberate catch-up campaigns and sustained community engagement.

## What I am unsure about

Administrative coverage estimates are imperfect. Some countries overcount (using outdated population denominators); others undercount (missing informal or mobile populations). The balanced panel also excludes countries without data in all three years, which may disproportionately exclude fragile states where the vaccination shock was worst.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/10_vaccination_shock).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 10 complete.")

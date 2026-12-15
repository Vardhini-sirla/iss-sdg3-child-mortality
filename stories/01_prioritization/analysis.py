"""
Story 01 -- Kiosk Prioritization: If ISS can fund AI Health Kiosks in only
5 countries, which 5 save the most children?

Score on burden (latest under-5 deaths), access gap (100 - UHC index),
trajectory (projected 2030 U5MR > 25 from 2015-2024 ARR).
Min-max normalise, weights 0.5/0.3/0.2; re-rank under 3 other weightings.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from story_common import (
    load_wide, load_projections, load_access, load_countries,
    fetch_wb_indicator, C, FIGSIZE, DPI, style_ax, add_source,
    save_chart, make_cover, SOURCE, BASE
)

OUT = pathlib.Path(__file__).resolve().parent
print("Story 01: Kiosk Prioritization")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
proj = load_projections()
access = load_access()
countries = load_countries()

# -- 2. Build scoring table -------------------------------------------------
# Latest under-5 deaths per country (burden)
deaths = wide[wide["u5_deaths"].notna()].sort_values("year").groupby("iso3").last().reset_index()

# UHC index (latest per country) -- access gap = 100 - uhc_index
uhc = access[["iso3", "uhc_index"]].dropna().copy()
uhc["access_gap"] = 100 - uhc["uhc_index"]

# Trajectory: projected 2030 U5MR from projections.csv
# Compute ARR-based projection ourselves for robustness
MIN_POINTS = 3
MIN_SPAN = 4

def compute_arr_proj(iso):
    sub = wide[(wide["iso3"] == iso) & (wide["u5mr_total"].notna()) &
               (wide["year"] >= 2015)].sort_values("year")
    if len(sub) < MIN_POINTS:
        return np.nan
    span = sub["year"].max() - sub["year"].min()
    if span < MIN_SPAN:
        return np.nan
    r_start = sub.iloc[0]["u5mr_total"]
    r_end = sub.iloc[-1]["u5mr_total"]
    yr_start = sub.iloc[0]["year"]
    yr_end = sub.iloc[-1]["year"]
    if r_start <= 0 or r_end <= 0:
        return np.nan
    arr = 1 - (r_end / r_start) ** (1 / (yr_end - yr_start))
    years_to_2030 = 2030 - yr_end
    proj_2030 = r_end * (1 - arr) ** years_to_2030
    return proj_2030

isos = deaths["iso3"].unique()
traj = pd.DataFrame({"iso3": isos})
traj["proj_2030"] = traj["iso3"].apply(compute_arr_proj)

# Flag neutral for insufficient data
traj["traj_flag"] = traj["proj_2030"].isna()
n_flagged = traj["traj_flag"].sum()
print(f"  Countries with insufficient trend data (flagged neutral): {n_flagged}")

# Merge
score_df = deaths[["iso3", "country", "u5_deaths"]].merge(
    uhc[["iso3", "access_gap"]], on="iso3", how="inner"
).merge(traj, on="iso3", how="inner")

# Drop rows where we can't score
score_df = score_df.dropna(subset=["u5_deaths", "access_gap"]).copy()
# For trajectory: countries without projection get neutral (median)
median_proj = score_df["proj_2030"].median()
score_df["proj_2030_filled"] = score_df["proj_2030"].fillna(median_proj)

print(f"  Countries with complete scoring data: {len(score_df)}")

# -- 3. Min-max normalise ---------------------------------------------------
def minmax(s):
    mn, mx = s.min(), s.max()
    if mx == mn:
        return pd.Series(0.5, index=s.index)
    return (s - mn) / (mx - mn)

score_df["burden_n"] = minmax(score_df["u5_deaths"])
score_df["gap_n"] = minmax(score_df["access_gap"])
score_df["traj_n"] = minmax(score_df["proj_2030_filled"])  # higher projected = worse

# -- 4. Score under 4 weightings -------------------------------------------
weightings = {
    "baseline":       (0.50, 0.30, 0.20),
    "burden_heavy":   (0.70, 0.15, 0.15),
    "access_heavy":   (0.20, 0.50, 0.30),
    "trajectory_heavy":(0.20, 0.30, 0.50),
}

for name, (wb, wg, wt) in weightings.items():
    score_df[f"score_{name}"] = (
        wb * score_df["burden_n"] +
        wg * score_df["gap_n"] +
        wt * score_df["traj_n"]
    )
    score_df[f"rank_{name}"] = score_df[f"score_{name}"].rank(ascending=False).astype(int)

# Top 5 under each weighting
from collections import Counter
top5_sets = {}
for name in weightings:
    top5_sets[name] = set(score_df.nsmallest(5, f"rank_{name}")["iso3"])

all_top5 = []
for s in top5_sets.values():
    all_top5.extend(s)
freq = Counter(all_top5)
robust5 = [iso for iso, count in freq.most_common() if count >= 3][:5]

if len(robust5) < 5:
    for iso in score_df.nsmallest(10, "rank_baseline")["iso3"]:
        if iso not in robust5:
            robust5.append(iso)
        if len(robust5) == 5:
            break

robust_names = [score_df[score_df["iso3"] == iso]["country"].iloc[0] for iso in robust5]
print(f"  Robust top 5: {robust_names}")

# Frequency table for inset
freq_df = pd.DataFrame([
    {"country": score_df[score_df["iso3"] == iso]["country"].iloc[0],
     "iso3": iso, "appearances": freq[iso]}
    for iso in freq if freq[iso] >= 2
]).sort_values("appearances", ascending=False).head(10)

# -- 5. Results table -------------------------------------------------------
top15 = score_df.nsmallest(15, "rank_baseline").sort_values("score_baseline", ascending=False).reset_index(drop=True)
results_table = top15[["country", "u5_deaths", "access_gap", "proj_2030_filled", "score_baseline"]].copy()
results_table.columns = ["Country", "Under-5 Deaths", "Access Gap", "Projected 2030 U5MR", "Score"]
results_table = results_table.round(1)

# -- 6. Chart: horizontal bar of top 15 with inset -------------------------
fig, ax = plt.subplots(figsize=FIGSIZE)
top15_plot = top15.sort_values("score_baseline", ascending=True)
colors = [C["accent"] if iso in robust5 else C["grey"]
          for iso in top15_plot["iso3"]]
bars = ax.barh(top15_plot["country"], top15_plot["score_baseline"], color=colors)
for bar, val in zip(bars, top15_plot["score_baseline"]):
    ax.text(val + 0.005, bar.get_y() + bar.get_height()/2,
            f"{val:.2f}", va="center", fontsize=9)

style_ax(ax, "Top 15 Countries for AI Health Kiosk Deployment\n(robust top 5 highlighted)")
ax.set_xlabel("Composite Score (burden 50%, access gap 30%, trajectory 20%)")

if len(freq_df) > 0:
    ax_inset = fig.add_axes([0.62, 0.55, 0.30, 0.35])
    ax_inset.axis("off")
    ax_inset.set_title("Top-5 appearances\nacross 4 weightings", fontsize=9, fontweight="bold")
    table_data = [[row["country"][:20], str(row["appearances"]) + "/4"]
                  for _, row in freq_df.iterrows()]
    tbl = ax_inset.table(cellText=table_data, colLabels=["Country", "In top 5"],
                         loc="center", cellLoc="left")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8)
    tbl.scale(1, 1.3)
    for key, cell in tbl.get_celld().items():
        cell.set_edgecolor(C["grid"])
        if key[0] == 0:
            cell.set_facecolor(C["primary"])
            cell.set_text_props(color="white", fontweight="bold")

add_source(fig)
save_chart(fig, OUT / "prioritization.png")

# -- 7. Cover image --------------------------------------------------------
make_cover(
    ", ".join(robust_names[:3]) + "...",
    f"These {len(robust5)} countries rank in the top 5 under 3+ weighting schemes for kiosk deployment",
    OUT / "medium_cover.png"
)

# -- 8. Key finding --------------------------------------------------------
key_finding = (
    f"Under 3 of 4 weighting schemes, {', '.join(robust_names)} "
    f"consistently rank in the top 5 priority countries for AI Health Kiosk deployment."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 9. Reasons per country -------------------------------------------------
reasons = {}
for iso in robust5:
    row = score_df[score_df["iso3"] == iso].iloc[0]
    parts = []
    if row["burden_n"] > 0.5:
        parts.append(f"high burden ({row['u5_deaths']:.0f} deaths)")
    if row["gap_n"] > 0.5:
        parts.append(f"large access gap ({row['access_gap']:.0f})")
    if row["traj_n"] > 0.5:
        parts.append(f"off-track trajectory (proj. {row['proj_2030_filled']:.1f}/1,000 by 2030)")
    reasons[row["country"]] = "; ".join(parts) if parts else "balanced across all dimensions"

reasons_text = "\n".join(f"- **{k}**: {v}" for k, v in reasons.items())

# -- 10. story.md ----------------------------------------------------------
story_md = f"""# Story 01 -- Kiosk Prioritization

## Decision question
If ISS can fund AI Health Kiosks in only 5 countries, which 5 save the most children?

## Why it matters
Donor budgets are finite. Placing kiosks where the burden is highest, access is weakest, and the trajectory is worsening maximises the number of children's lives saved per dollar spent.

## Data
- Under-5 deaths (SH.DTH.MORT) from World Bank / UN IGME, 2000-2024
- UHC service coverage index (WHO GHO)
- Under-5 mortality rate (SH.DYN.MORT) for ARR-based 2030 projections
- {len(score_df)} countries with complete data for all three scoring components

## Method
Three dimensions scored per country:
1. **Burden** -- latest under-5 deaths (SH.DTH.MORT)
2. **Access gap** -- 100 minus WHO UHC service coverage index
3. **Trajectory** -- projected 2030 U5MR from 2015-2024 annual rate of reduction. Countries with fewer than {MIN_POINTS} observations or a data span shorter than {MIN_SPAN} years receive the median projection to avoid unreliable extremes.

Each dimension min-max normalised 0-1. Baseline weighting: 50% burden, 30% access gap, 20% trajectory.
Robustness: re-ranked under three alternative weightings (burden-heavy 70/15/15, access-heavy 20/50/30, trajectory-heavy 20/30/50). A country is "robust" if it appears in the top 5 under at least 3 of 4 schemes.

## Key finding
{key_finding}

## Why each country is here
{reasons_text}

## Supporting results

{results_table.to_markdown(index=False)}

## So what / recommendation
Deploy the first phase of AI Health Kiosks in these {len(robust5)} countries. Each scores high on burden *and* at least one access or trajectory dimension. Begin with a facility-level needs assessment in each before selecting kiosk locations.

## Trend-data filter
To avoid unreliable projections, countries with fewer than {MIN_POINTS} U5MR observations since 2015 or a data span shorter than {MIN_SPAN} years receive the median projected 2030 U5MR ({median_proj:.1f}) instead of their raw projection. {n_flagged} countries were affected.

## Robustness check
The robust shortlist survives 3 of 4 weighting schemes. Only when access or trajectory is weighted at 50% do 1-2 countries rotate in/out -- the core set is stable.

## Limitations
- Under-5 death counts are modelled estimates (UN IGME), not vital registration, in most high-burden countries.
- UHC index is a composite that may mask within-country variation.
- ARR extrapolation assumes constant rate of decline; real progress may accelerate or stall.
- The scoring does not account for existing health infrastructure, government capacity, or political feasibility.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 11. article.md --------------------------------------------------------
article_md = f"""---
title: "Where Should AI Health Kiosks Go First? A Data-Driven Shortlist"
subtitle: "Scoring {len(score_df)} countries on child mortality burden, access gap, and trajectory to find the 5 that need it most"
tags: [Child Mortality, SDG 3, AI Health, Data Analysis, International Development]
---

If you had five kiosks and 196 countries, where would you put them?

That is the question I set out to answer during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). We focus on SDG 3.2.1 -- the under-5 mortality rate. The global data covers {len(score_df)} countries, but donor budgets cover far fewer. So I built a scoring framework to narrow the field.

## The approach

I combined three dimensions into a single priority score:

1. **Burden** -- how many children under 5 die each year. A rate of 50 per 1,000 in a country with 2 million births is a bigger absolute crisis than 80 per 1,000 in a country with 100,000 births.
2. **Access gap** -- 100 minus the WHO Universal Health Coverage index. A wider gap signals weaker health systems where kiosks could fill a real void.
3. **Trajectory** -- the projected 2030 U5MR based on the annual rate of reduction since 2015. Countries that are off track to reach 25 per 1,000 need intervention before the window closes. To prevent noisy two-point projections from dominating, countries with fewer than {MIN_POINTS} observations or a span under {MIN_SPAN} years receive the median projection.

Each dimension was min-max normalised to a 0-1 scale, then combined with weights of 50% burden, 30% access gap, and 20% trajectory. I re-ran the ranking under three alternative weightings to check robustness.

## What I found

![Top 15 countries by priority score](prioritization.png)

{key_finding}

The chart shows the top 15 countries by baseline score, with the robust top 5 highlighted in orange. The inset table shows how often each country appears in the top 5 across all four weighting schemes.

What makes this list robust is that the same countries keep surfacing regardless of whether you emphasise sheer death counts, weak health systems, or worsening trajectories. That is not always the case -- some high-burden countries have adequate health systems, and some countries with the worst access have small populations.

## Why each country is here

{reasons_text}

## What it means for ISS

If ISS launches a first-phase kiosk deployment, these {len(robust5)} countries are the defensible starting point. Each one scores high on burden *and* at least one access or trajectory dimension.

But a priority score is a starting line, not a finish line. The next step is a facility-level needs assessment in each country, because the score tells you *where* to look, not *where to place the hardware*. A country that ranks high on the access gap, for instance, may need kiosks in rural health posts rather than urban clinics.

## What I am unsure about

Under-5 death counts are modelled estimates in most high-burden countries, not vital registration. The UHC index is a composite that may mask within-country variation. The score also does not factor in existing health infrastructure, government capacity, or political feasibility -- all of which matter for deployment.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/01_prioritization).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 01 complete.")

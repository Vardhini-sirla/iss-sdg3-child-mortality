"""
Story 02 -- Impact Sizing: How many under-5 deaths would be avoided 2025-2030
if off-track countries reached 25 per 1,000?

Two scenarios:
  A) Upper bound: every off-track country instantly at 25 from 2025.
  B) Realistic: off-track countries reduce at the 75th-percentile ARR
     of all countries (2015-2024).

Births = crude birth rate x population (latest year, held constant).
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

# -- 2. Compute ARR for every country (2015-latest) -------------------------
MIN_POINTS = 3
MIN_SPAN = 4

def compute_arr(iso, start_year=2015):
    sub = wide[(wide["iso3"] == iso) & (wide["u5mr_total"].notna()) &
               (wide["year"] >= start_year)].sort_values("year")
    if len(sub) < MIN_POINTS or (sub["year"].max() - sub["year"].min()) < MIN_SPAN:
        return np.nan, np.nan
    r_start = sub.iloc[0]["u5mr_total"]
    r_end = sub.iloc[-1]["u5mr_total"]
    n_years = sub.iloc[-1]["year"] - sub.iloc[0]["year"]
    if r_start <= 0 or r_end <= 0:
        return np.nan, np.nan
    arr = 1 - (r_end / r_start) ** (1 / n_years)
    return arr, r_end

all_arrs = {}
for iso in wide["iso3"].unique():
    arr, r_latest = compute_arr(iso)
    if not np.isnan(arr):
        all_arrs[iso] = {"arr": arr, "latest_u5mr": r_latest}

# 75th-percentile ARR across ALL countries (not just off-track)
all_arr_values = [v["arr"] for v in all_arrs.values()]
p75_arr = np.percentile(all_arr_values, 75)
print(f"  75th-percentile ARR (all countries, 2015-2024): {p75_arr*100:.2f}%/yr")

# -- 3. Scenario A: upper bound (all off-track at 25 from 2025) -------------
results_upper = []
results_realistic = []

for iso, info in all_arrs.items():
    arr = info["arr"]
    r_latest = info["latest_u5mr"]
    births_row = demo[demo["iso3"] == iso]
    if births_row.empty:
        continue
    births = births_row.iloc[0]["births"]

    country_name = countries[countries["iso3"] == iso]["country"].values
    country_name = country_name[0] if len(country_name) > 0 else iso

    latest_year = wide[(wide["iso3"] == iso) & (wide["u5mr_total"].notna())]["year"].max()

    # --- Upper bound: avoided = sum( max(0, projected - 25)/1000 * births ) ---
    avoided_upper = 0
    for yr in range(2025, 2031):
        years_fwd = yr - latest_year
        if years_fwd < 0:
            years_fwd = 0
        proj_rate = r_latest * (1 - arr) ** years_fwd
        if proj_rate > 25:
            avoided_upper += (proj_rate - 25) / 1000 * births

    # --- Realistic: off-track countries use p75 ARR instead of their own ----
    avoided_realistic = 0
    for yr in range(2025, 2031):
        years_fwd = yr - latest_year
        if years_fwd < 0:
            years_fwd = 0
        proj_rate_own = r_latest * (1 - arr) ** years_fwd
        proj_rate_p75 = r_latest * (1 - p75_arr) ** years_fwd
        # Only count for off-track countries (projected > 25 on own trend)
        if proj_rate_own > 25 and proj_rate_p75 < proj_rate_own:
            avoided_realistic += (proj_rate_own - max(proj_rate_p75, 25)) / 1000 * births

    if avoided_upper > 0:
        results_upper.append({
            "iso3": iso, "country": country_name, "arr": arr,
            "latest_u5mr": r_latest, "births": births,
            "avoided_deaths": avoided_upper,
        })

    if avoided_realistic > 0:
        results_realistic.append({
            "iso3": iso, "country": country_name, "arr": arr,
            "latest_u5mr": r_latest, "births": births,
            "avoided_deaths": avoided_realistic,
        })

rdf_upper = pd.DataFrame(results_upper).sort_values("avoided_deaths", ascending=False).reset_index(drop=True)
rdf_realistic = pd.DataFrame(results_realistic).sort_values("avoided_deaths", ascending=False).reset_index(drop=True)

total_upper = rdf_upper["avoided_deaths"].sum()
total_realistic = rdf_realistic["avoided_deaths"].sum()
top10_upper = rdf_upper.head(10)
top10_share_upper = top10_upper["avoided_deaths"].sum() / total_upper * 100

print(f"\n  Scenario A (upper bound — all at 25 from 2025):")
print(f"    Total avoided deaths 2025-2030: {total_upper:,.0f}")
print(f"    Off-track countries: {len(rdf_upper)}")
print(f"    Top 10 share: {top10_share_upper:.1f}%")

print(f"\n  Scenario B (realistic — off-track at p75 ARR = {p75_arr*100:.2f}%/yr):")
print(f"    Total avoided deaths 2025-2030: {total_realistic:,.0f}")
print(f"    Countries benefiting: {len(rdf_realistic)}")

# Sensitivity
sens_lo_upper = total_upper * 0.9
sens_hi_upper = total_upper * 1.1
sens_lo_real = total_realistic * 0.9
sens_hi_real = total_realistic * 1.1

# -- 4. Chart: side-by-side top 10 bars with both scenarios -----------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIGSIZE)

# Panel A: upper bound
top10u = rdf_upper.head(10).copy()
bars = ax1.barh(range(len(top10u)), top10u["avoided_deaths"] / 1000,
                color=C["accent"], edgecolor="white", linewidth=0.5)
for i, (_, row) in enumerate(top10u.iterrows()):
    ax1.text(row["avoided_deaths"]/1000 + total_upper*0.003/1000, i,
             f"{row['avoided_deaths']/1000:.0f}k", va="center", fontsize=8, fontweight="bold")
ax1.set_yticks(range(len(top10u)))
ax1.set_yticklabels([c[:20] for c in top10u["country"]])
ax1.invert_yaxis()
ax1.set_xlabel("Avoided Deaths (thousands)")
style_ax(ax1, f"Scenario A: Upper Bound\n(all off-track at 25; total {total_upper/1e6:.1f}M)")

# Panel B: realistic
top10r = rdf_realistic.head(10).copy()
bars2 = ax2.barh(range(len(top10r)), top10r["avoided_deaths"] / 1000,
                 color=C["primary"], edgecolor="white", linewidth=0.5)
for i, (_, row) in enumerate(top10r.iterrows()):
    ax2.text(row["avoided_deaths"]/1000 + total_realistic*0.003/1000, i,
             f"{row['avoided_deaths']/1000:.0f}k", va="center", fontsize=8, fontweight="bold")
ax2.set_yticks(range(len(top10r)))
ax2.set_yticklabels([c[:20] for c in top10r["country"]])
ax2.invert_yaxis()
ax2.set_xlabel("Avoided Deaths (thousands)")
style_ax(ax2, f"Scenario B: Realistic (p75 ARR)\n(off-track at {p75_arr*100:.1f}%/yr; total {total_realistic/1e6:.1f}M)")

fig.suptitle("Avoidable Under-5 Deaths 2025-2030: Two Scenarios", fontsize=16, fontweight="bold", y=1.02)
add_source(fig)
fig.tight_layout(rect=[0, 0.03, 1, 0.98])
save_chart(fig, OUT / "impact_sizing.png")

# -- 5. Cover & key finding ------------------------------------------------
make_cover(
    f"{total_realistic/1e6:.1f}M - {total_upper/1e6:.1f}M",
    f"under-5 deaths avoidable 2025-2030 (realistic to upper bound)",
    OUT / "medium_cover.png"
)

key_finding = (
    f"Upper bound: {total_upper/1e6:.1f}M under-5 deaths avoidable 2025-2030 if every off-track "
    f"country instantly reached 25/1,000 (top 10 hold {top10_share_upper:.0f}%). "
    f"Realistic scenario: {total_realistic/1e6:.1f}M avoidable if off-track countries "
    f"accelerated to the 75th-percentile ARR ({p75_arr*100:.1f}%/yr). "
    f"Sensitivity (births +/-10%): upper bound {sens_lo_upper/1e6:.1f}M-{sens_hi_upper/1e6:.1f}M, "
    f"realistic {sens_lo_real/1e6:.1f}M-{sens_hi_real/1e6:.1f}M."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 6. Results table -------------------------------------------------------
res_table = top10_upper[["country", "latest_u5mr", "births", "avoided_deaths"]].copy()
res_table["births"] = (res_table["births"] / 1e6).round(2)
res_table["avoided_deaths"] = (res_table["avoided_deaths"] / 1000).round(1)
res_table.columns = ["Country", "Latest U5MR", "Births (M)", "Avoided Deaths (thousands)"]

# -- 7. story.md -----------------------------------------------------------
story_md = f"""# Story 02 -- Impact Sizing

## Decision question
How many under-5 deaths would be avoided 2025-2030 if off-track countries reached 25 per 1,000?

## Why it matters
The SDG 3.2.1 target is 25 per 1,000 live births by 2030. Knowing the total avoidable burden helps ISS communicate the stakes and size programmes appropriately.

## Data
- Under-5 mortality rate (SH.DYN.MORT) 2015-2024
- Crude birth rate (SP.DYN.CBRT.IN) and total population (SP.POP.TOTL), latest year held constant
- {len(rdf_upper)} off-track countries with sufficient data

## Method
1. Compute annual rate of reduction (ARR) from 2015 to latest year per country (requires {MIN_POINTS}+ observations spanning {MIN_SPAN}+ years).
2. Compute the 75th-percentile ARR across all {len(all_arrs)} countries with data: **{p75_arr*100:.1f}%/yr**.
3. Births = crude birth rate / 1,000 x population (latest year, held constant).
4. **Scenario A (upper bound)**: every off-track country at 25/1,000 from 2025. Avoided deaths = sum(max(0, projected - 25)/1,000 x births) across years.
5. **Scenario B (realistic)**: off-track countries accelerate to the p75 ARR. Avoided deaths = improvement vs own trajectory, floored at 25.
6. Sensitivity: births +/-10%.

## Key finding
{key_finding}

## Supporting results (upper bound, top 10)

{res_table.to_markdown(index=False)}

## Scenario comparison

| Scenario | Total avoidable deaths | Sensitivity (births +/-10%) |
|----------|----------------------:|----------------------------|
| A: Upper bound (at 25 from 2025) | {total_upper/1e6:.1f}M | {sens_lo_upper/1e6:.1f}M - {sens_hi_upper/1e6:.1f}M |
| B: Realistic (p75 ARR = {p75_arr*100:.1f}%/yr) | {total_realistic/1e6:.1f}M | {sens_lo_real/1e6:.1f}M - {sens_hi_real/1e6:.1f}M |

## So what / recommendation
The upper bound ({total_upper/1e6:.1f}M) represents the maximum prize; the realistic scenario ({total_realistic/1e6:.1f}M) shows what is achievable by bringing lagging countries up to what good performers already manage. Even the realistic estimate is in the millions, confirming that targeted intervention in off-track countries offers enormous impact.

## Limitations
- Birth rates and population are held constant at their latest values; in reality both are changing.
- ARR extrapolation assumes a constant rate of decline; actual progress may accelerate or stall.
- Under-5 death counts are modelled estimates (UN IGME), not vital registration, in most high-burden countries.
- The 25/1,000 target is treated as achievable for all countries; some may face structural barriers.
- The p75 ARR benchmark assumes off-track countries can match the pace of better-performing peers, which may be optimistic for some fragile states.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 8. article.md ---------------------------------------------------------
article_md = f"""---
title: "How Many Children Could Be Saved? Sizing the Under-5 Mortality Gap"
subtitle: "Two scenarios bracket the prize: {total_realistic/1e6:.1f}M to {total_upper/1e6:.1f}M avoidable deaths in 6 years"
tags: [Child Mortality, SDG 3, Impact Analysis, Data Analysis, International Development]
---

How many children under 5 could survive between 2025 and 2030 if the world got serious about the SDG target of 25 deaths per 1,000 live births? The answer depends on what "getting serious" means, so I built two scenarios during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS).

## Two scenarios

**Scenario A (upper bound):** Every off-track country drops to 25/1,000 starting in 2025. This is the theoretical maximum — {total_upper/1e6:.1f} million avoidable deaths. It represents the full cost of inaction.

**Scenario B (realistic):** Off-track countries accelerate their rate of decline to the 75th percentile of all countries ({p75_arr*100:.1f}%/yr) — the pace already achieved by good performers. This yields {total_realistic/1e6:.1f} million avoidable deaths.

## What I found

![Two scenarios for avoidable deaths](impact_sizing.png)

The top 10 countries in the upper-bound scenario account for {top10_share_upper:.0f}% of the total avoidable deaths. The concentration is similar in the realistic scenario — the same high-burden countries dominate both lists.

Under a sensitivity analysis varying births by +/-10%, the upper bound ranges from {sens_lo_upper/1e6:.1f}M to {sens_hi_upper/1e6:.1f}M and the realistic scenario from {sens_lo_real/1e6:.1f}M to {sens_hi_real/1e6:.1f}M.

## What it means for ISS

Even the realistic scenario — asking lagging countries to match what good performers already achieve — saves millions of lives. This frames the kiosk deployment decision: the prize is large, it is concentrated in a handful of countries, and the benchmark is not hypothetical but already demonstrated by peers.

## What I am unsure about

Birth rates are changing, and in some countries they are rising faster than expected. The ARR projection assumes steady decline, but pandemics, conflicts, and economic shocks can stall or reverse progress. The p75 ARR benchmark may be optimistic for fragile states facing structural barriers. These estimates are scenarios, not forecasts.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/02_impact_sizing).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 02 complete.")

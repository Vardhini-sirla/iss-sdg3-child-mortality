"""
Story 09 -- Girls vs Boys: Where are girls dying at unexpectedly high rates?
Boys normally have higher U5MR; compute female/male ratio per country (latest
and 2000); flag countries with ratio >= 1.0 or well above global median.
Chart: dot plot of ratios with an expected band.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from story_common import (
    load_wide, load_countries,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE
)

OUT = pathlib.Path(__file__).resolve().parent
print("Story 09: Girls vs Boys")

# -- 1. Load data -----------------------------------------------------------
wide = load_wide()
countries = load_countries()

# Filter to countries with both male and female U5MR
df = wide.dropna(subset=["u5mr_female", "u5mr_male"]).copy()
df = df[(df["u5mr_female"] > 0) & (df["u5mr_male"] > 0)].copy()
df["fm_ratio"] = df["u5mr_female"] / df["u5mr_male"]

# Latest year per country
latest = df.sort_values("year").groupby("iso3").last().reset_index()
# 2000 data
yr2000 = df[df["year"] == 2000].copy()

# Global median ratio
global_median_latest = latest["fm_ratio"].median()
global_median_2000 = yr2000["fm_ratio"].median() if len(yr2000) > 0 else np.nan

print(f"  Countries with sex-disaggregated U5MR (latest): {len(latest)}")
print(f"  Global median F/M ratio (latest): {global_median_latest:.3f}")
print(f"  Global median F/M ratio (2000): {global_median_2000:.3f}")

# -- 2. Flag countries with high female/male ratio -------------------------
# Biological expectation: boys have ~10-20% higher mortality => ratio ~0.83-0.91
# Flag if ratio >= 1.0 (girls dying at equal or higher rate than boys)
# or if ratio > global_median + 1.5 * IQR (well above median)
q1 = latest["fm_ratio"].quantile(0.25)
q3 = latest["fm_ratio"].quantile(0.75)
iqr = q3 - q1
high_threshold = global_median_latest + 1.5 * iqr

latest["flag_equal"] = latest["fm_ratio"] >= 1.0
latest["flag_high"] = latest["fm_ratio"] > high_threshold
latest["flagged"] = latest["flag_equal"] | latest["flag_high"]

n_equal = latest["flag_equal"].sum()
n_high = latest["flag_high"].sum()
n_flagged = latest["flagged"].sum()

print(f"  Countries with ratio >= 1.0: {n_equal}")
print(f"  Countries above upper fence ({high_threshold:.3f}): {n_high}")
print(f"  Total flagged: {n_flagged}")

flagged_countries = latest[latest["flagged"]].sort_values("fm_ratio", ascending=False)

# -- 3. Trend: merge 2000 and latest ---------------------------------------
if len(yr2000) > 0:
    trend_df = latest[["iso3", "country", "fm_ratio"]].rename(columns={"fm_ratio": "ratio_latest"})
    yr2000_sub = yr2000[["iso3", "fm_ratio"]].rename(columns={"fm_ratio": "ratio_2000"})
    trend_df = trend_df.merge(yr2000_sub, on="iso3", how="inner")
    trend_df["change"] = trend_df["ratio_latest"] - trend_df["ratio_2000"]
    n_worsened = (trend_df["change"] > 0).sum()
    n_improved = (trend_df["change"] < 0).sum()
    median_change = trend_df["change"].median()
else:
    trend_df = pd.DataFrame()
    n_worsened = n_improved = 0
    median_change = 0

# -- 4. Chart: dot plot of ratios with expected band -----------------------
fig, ax = plt.subplots(figsize=FIGSIZE)

# Sort by ratio
plot_df = latest.sort_values("fm_ratio", ascending=True).reset_index(drop=True)
n_countries = len(plot_df)

# Expected band (biological: ~0.83-0.91)
ax.axvspan(0.83, 0.91, alpha=0.15, color=C["balanced"], label="Expected biological range (0.83-0.91)")
ax.axvline(1.0, color=C["worsen"], linewidth=1.5, linestyle="--", alpha=0.7, label="Parity (ratio = 1.0)")
ax.axvline(global_median_latest, color=C["primary"], linewidth=1.5, linestyle=":",
           alpha=0.7, label=f"Global median ({global_median_latest:.3f})")

# Plot all countries as dots
colors = [C["worsen"] if row["flagged"] else C["grey"]
          for _, row in plot_df.iterrows()]
ax.scatter(plot_df["fm_ratio"], range(n_countries), s=15, c=colors, alpha=0.6, edgecolors="none")

# Label flagged countries
for i, (_, row) in enumerate(plot_df.iterrows()):
    if row["flagged"]:
        ax.annotate(row["country"][:18], (row["fm_ratio"], i),
                    fontsize=6, color=C["worsen"], fontweight="bold",
                    xytext=(5, 0), textcoords="offset points")

ax.set_ylabel("Countries (sorted by ratio)")
ax.set_xlabel("Female / Male U5MR ratio")
ax.set_yticks([])
ax.legend(loc="upper left", fontsize=8)

style_ax(ax, f"Female/Male Under-5 Mortality Ratio by Country (Latest Year)\n"
             f"({n_flagged} countries flagged for possible excess female mortality)")
add_source(fig, SOURCE + "\nNote: Biological expectation is a lower female U5MR. Deviations may reflect data quality or gender discrimination.")
save_chart(fig, OUT / "girls_vs_boys.png")

# -- 5. Cover & key finding ------------------------------------------------
make_cover(
    f"{n_equal}",
    f"countries have a female/male U5MR ratio >= 1.0, suggesting possible excess female mortality",
    OUT / "medium_cover.png"
)

key_finding = (
    f"Boys biologically have higher under-5 mortality (expected F/M ratio ~0.83-0.91). "
    f"In the latest data, {n_equal} countries show a ratio >= 1.0 (girls dying at equal or higher "
    f"rates than boys), and {n_flagged} total are flagged for possible excess female mortality. "
    f"Note: biological expectations, modelled estimates, and data quality differences mean these "
    f"flags require careful interpretation, not automatic attribution to gender discrimination."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 6. story.md -----------------------------------------------------------
flagged_list = ", ".join(flagged_countries["country"].head(10).tolist())

story_md = f"""# Story 09 -- Girls vs Boys

## Decision question
Where are girls dying at unexpectedly high rates?

## Why it matters
Boys have a biological disadvantage in early life, so a female/male U5MR ratio below 1.0 is expected. Countries where this ratio approaches or exceeds 1.0 may have factors -- gender discrimination in healthcare access, nutrition, or care-seeking behaviour -- that disproportionately harm girls.

## Data
- Under-5 mortality rate by sex (SH.DYN.MORT.FE, SH.DYN.MORT.MA), 2000-latest
- {len(latest)} countries with sex-disaggregated data

## Method
1. Compute female/male U5MR ratio per country for the latest available year and for 2000.
2. Flag countries where the ratio >= 1.0 (girls dying at equal or higher rates) or where the ratio exceeds the global median by more than 1.5 * IQR.
3. Expected biological range: approximately 0.83-0.91 (boys have 10-20% higher neonatal vulnerability).

## Key finding
{key_finding}

## Flagged countries (top 10 by ratio)
{flagged_list}

## Trend
{'Median change in F/M ratio from 2000 to latest: ' + f'{median_change:+.3f}. {n_worsened} countries worsened (ratio increased), {n_improved} improved.' if len(trend_df) > 0 else 'Trend comparison not available.'}

## Important caveats
- **Biological expectation**: Boys naturally have higher mortality, especially in the neonatal period. A ratio near 0.87 is biologically normal, not evidence of gender bias against boys.
- **Data quality**: Both estimates are modelled (UN IGME) and their ratio inherits compounded uncertainty. Small differences may be within the margin of error.
- **Interpretation**: A ratio >= 1.0 is a flag for investigation, not proof of discrimination. It could reflect data quality issues, small-population noise, or genuine gender disparities in healthcare access.

## Limitations
- Modelled estimates carry uncertainty not visible in point ratios.
- Within-country variation (by wealth, urban/rural, ethnicity) is not captured.
- The biological "expected" range is approximate and varies by context.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Where Are Girls Dying at Unexpectedly High Rates?"
subtitle: "A sex-disaggregated analysis of under-5 mortality flags {n_flagged} countries for closer investigation"
tags: [Child Mortality, SDG 3, Gender, Data Analysis, International Development]
---

Boys are biologically more vulnerable in early life. Their higher neonatal mortality means that in most countries, the female/male under-5 mortality ratio falls between 0.83 and 0.91. When it rises above that range -- or above 1.0 -- something may be going wrong.

I explored this pattern during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The question is sensitive and the data must be handled carefully.

## The numbers

Across {len(latest)} countries with sex-disaggregated data, the global median F/M ratio is {global_median_latest:.3f}. That is within the expected biological range.

But {n_equal} countries show a ratio of 1.0 or higher, meaning girls are dying at equal or higher rates than boys. A total of {n_flagged} countries are flagged when we also include those well above the global median.

## The chart

![Female/male ratio dot plot](girls_vs_boys.png)

Each dot is a country. The green band marks the expected biological range (0.83-0.91). The red dashed line marks parity (1.0). Countries to the right of the red line have higher female than male under-5 mortality.

## What this does and does not mean

A ratio above 1.0 is a flag, not a conviction. It could reflect:
- **Gender discrimination** in healthcare access, nutrition, or care-seeking behaviour
- **Data quality** issues -- both estimates are modelled, and their ratio compounds uncertainty
- **Small-population noise** in countries with few births

The flagged countries include {flagged_list}. Some of these are well-documented cases of excess female mortality. Others may be data artefacts.

## What it means for ISS

Kiosks deployed in flagged countries should include gender-sensitive screening protocols. If a kiosk detects that girls in a community are presenting later or less frequently than boys, that is a signal worth escalating.

But the data alone cannot tell us why the ratio is elevated. That requires local investigation.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/09_girls_vs_boys).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 09 complete.")

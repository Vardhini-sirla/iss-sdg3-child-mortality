"""
Story 03 -- Positive Deviance: OLS log U5MR ~ log GDP pc (latest).
Top 10 over/under-performers by residual; compare medians of UHC index,
DTP3 immunization, skilled birth attendance, and physicians.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.api as sm
from story_common import (
    load_access, load_countries, fetch_wb_indicator,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE
)

OUT = pathlib.Path(__file__).resolve().parent
print("Story 03: Positive Deviance")

# -- 1. Load data -----------------------------------------------------------
access = load_access()
countries = load_countries()

# Fetch additional indicators
dtp3 = fetch_wb_indicator("SH.IMM.IDPT", "dtp3")
sba = fetch_wb_indicator("SH.STA.BRTC.ZS", "skilled_birth")

# Latest per country
dtp3_latest = dtp3.dropna(subset=["dtp3"]).sort_values("year").groupby("iso3").last().reset_index()[["iso3", "dtp3"]]
sba_latest = sba.dropna(subset=["skilled_birth"]).sort_values("year").groupby("iso3").last().reset_index()[["iso3", "skilled_birth"]]

# Build cross-section
df = access[["iso3", "country", "u5mr", "gdp_pc", "uhc_index", "physicians"]].copy()
df = df.merge(dtp3_latest, on="iso3", how="left")
df = df.merge(sba_latest, on="iso3", how="left")

# Filter to countries with both U5MR and GDP
df = df.dropna(subset=["u5mr", "gdp_pc"]).copy()
df = df[(df["u5mr"] > 0) & (df["gdp_pc"] > 0)].copy()
df["log_u5mr"] = np.log(df["u5mr"])
df["log_gdp"] = np.log(df["gdp_pc"])

# Exclude aggregates
agg_isos = set(countries[countries["is_aggregate"].astype(bool)]["iso3"])
df = df[~df["iso3"].isin(agg_isos)].copy()

print(f"  Cross-section: {len(df)} countries")

# -- 2. OLS regression ------------------------------------------------------
X = sm.add_constant(df["log_gdp"])
model = sm.OLS(df["log_u5mr"], X).fit()
df["residual"] = model.resid
r_squared = model.rsquared

print(f"  R-squared: {r_squared:.3f}")
print(f"  Coefficient on log GDP: {model.params.iloc[1]:.3f}")

# Top 10 over-performers (most negative residual = lower mortality than expected)
over = df.nsmallest(10, "residual").copy()
# Top 10 under-performers (most positive residual)
under = df.nlargest(10, "residual").copy()

# -- 3. Compare medians of health indicators --------------------------------
compare_vars = ["uhc_index", "dtp3", "skilled_birth", "physicians"]
comparison = pd.DataFrame(index=["Over-performers (top 10)", "Under-performers (top 10)", "All countries"])
for var in compare_vars:
    comparison.loc["Over-performers (top 10)", var] = over[var].median()
    comparison.loc["Under-performers (top 10)", var] = under[var].median()
    comparison.loc["All countries", var] = df[var].median()
comparison = comparison.round(1)

print("\n  Comparison of medians:")
print(comparison.to_string())

# -- 4. Chart: scatter with fit line + 95% band ----------------------------
fig, ax = plt.subplots(figsize=FIGSIZE)

# All countries
ax.scatter(df["log_gdp"], df["log_u5mr"], s=25, alpha=0.4, color=C["grey"],
           edgecolors="none", zorder=2)

# Fit line + 95% band
x_line = np.linspace(df["log_gdp"].min(), df["log_gdp"].max(), 100)
X_pred = sm.add_constant(x_line)
pred = model.get_prediction(X_pred)
pred_summary = pred.summary_frame(alpha=0.05)

ax.plot(x_line, pred_summary["mean"], color=C["primary"], linewidth=2, zorder=3)
ax.fill_between(x_line, pred_summary["obs_ci_lower"], pred_summary["obs_ci_upper"],
                alpha=0.1, color=C["primary"], zorder=1)
ax.fill_between(x_line, pred_summary["mean_ci_lower"], pred_summary["mean_ci_upper"],
                alpha=0.25, color=C["primary"], zorder=1)

# Label over-performers (green)
for _, row in over.iterrows():
    ax.scatter(row["log_gdp"], row["log_u5mr"], s=60, color=C["improve"],
               edgecolors="white", linewidth=0.5, zorder=4)
    ax.annotate(row["country"][:15], (row["log_gdp"], row["log_u5mr"]),
                fontsize=7, color=C["improve"], fontweight="bold",
                xytext=(5, -5), textcoords="offset points")

# Label under-performers (red)
for _, row in under.iterrows():
    ax.scatter(row["log_gdp"], row["log_u5mr"], s=60, color=C["worsen"],
               edgecolors="white", linewidth=0.5, zorder=4)
    ax.annotate(row["country"][:15], (row["log_gdp"], row["log_u5mr"]),
                fontsize=7, color=C["worsen"], fontweight="bold",
                xytext=(5, 5), textcoords="offset points")

style_ax(ax, f"Under-5 Mortality vs GDP per Capita (R\u00b2 = {r_squared:.2f})\n"
             f"Green = lower mortality than expected; Red = higher")
ax.set_xlabel("log GDP per capita (current US$)")
ax.set_ylabel("log Under-5 Mortality Rate (per 1,000)")
add_source(fig)
save_chart(fig, OUT / "positive_deviance.png")

# -- 5. Cover & key finding ------------------------------------------------
top_over = over.iloc[0]["country"]
top_under = under.iloc[0]["country"]

make_cover(
    f"R\u00b2 = {r_squared:.2f}",
    f"Income explains {r_squared*100:.0f}% of mortality variation; {top_over} is the top over-performer",
    OUT / "medium_cover.png"
)

key_finding = (
    f"Income explains {r_squared*100:.0f}% of cross-country variation in under-5 mortality "
    f"(R\u00b2 = {r_squared:.2f}). Over-performers have median UHC index of "
    f"{comparison.loc['Over-performers (top 10)', 'uhc_index']:.0f} vs "
    f"{comparison.loc['Under-performers (top 10)', 'uhc_index']:.0f} for under-performers. "
    f"However, modelled estimates and data quality differences may partly explain some countries "
    f"appearing to 'beat' expectations."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 6. story.md -----------------------------------------------------------
over_list = ", ".join(over["country"].head(5).tolist())
under_list = ", ".join(under["country"].head(5).tolist())

story_md = f"""# Story 03 -- Positive Deviance

## Decision question
Which countries beat mortality expectations given their income level?

## Why it matters
If some countries achieve lower child mortality than their GDP predicts, understanding what they do differently can guide kiosk programming and policy recommendations. Over-performers may have health system features worth replicating.

## Data
- Latest-year cross-section: U5MR (SH.DYN.MORT), GDP per capita (NY.GDP.PCAP.CD)
- UHC index (WHO GHO), DTP3 immunization (SH.IMM.IDPT), skilled birth attendance (SH.STA.BRTC.ZS), physicians per 1,000 (SH.MED.PHYS.ZS)
- {len(df)} countries in the regression

## Method
OLS: log(U5MR) ~ log(GDP per capita). Residuals identify over-performers (negative = lower mortality than expected) and under-performers (positive). Compare medians of health service indicators across the two groups.

## Key finding
{key_finding}

## Over-performers (top 5)
{over_list}

## Under-performers (top 5)
{under_list}

## Service indicator comparison

{comparison.to_markdown()}

## Caveat
Countries that appear to "beat" expectations may benefit from more complete vital registration, different estimation methods, or small-population effects. Modelled estimates (UN IGME) carry uncertainty that is not reflected in point-estimate residuals. These results suggest -- but do not prove -- a health-system advantage.

## So what / recommendation
Investigate the health policies of the top over-performers, particularly their immunization coverage and skilled birth attendance rates. These may point to specific kiosk services (e.g., vaccine scheduling, prenatal screening) that contribute most to survival gains.

## Limitations
- Cross-sectional OLS cannot establish causation.
- GDP per capita does not capture inequality; a high national average can mask rural poverty.
- UHC index and physician density have sparse coverage in some low-income countries.
- Residuals are sensitive to outliers and to the functional form of the GDP-mortality relationship.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Which Countries Beat the Odds on Child Survival?"
subtitle: "An income-adjusted ranking reveals where health systems punch above their weight -- and where they fall short"
tags: [Child Mortality, SDG 3, Positive Deviance, Regression, International Development]
---

Richer countries have lower child mortality. That much is obvious. But how much of the variation does income actually explain -- and what about the countries that do better or worse than their wealth would predict?

I explored this question during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS), using a simple but revealing technique: regress log(under-5 mortality) on log(GDP per capita) and study the residuals.

## The approach

A log-log regression of U5MR on GDP per capita across {len(df)} countries yields an R-squared of {r_squared:.2f}. That means income explains about {r_squared*100:.0f}% of the variation. The other {(1-r_squared)*100:.0f}% is where the action is.

Countries with the most negative residuals -- those whose child mortality is much lower than their income would predict -- are the over-performers. Countries with the most positive residuals are the under-performers.

## What I found

![Positive deviance scatter plot](positive_deviance.png)

The top over-performers include {over_list}. The top under-performers include {under_list}.

What separates the two groups? I compared medians across four health-system indicators:

- **UHC index**: {comparison.loc['Over-performers (top 10)', 'uhc_index']:.0f} (over) vs {comparison.loc['Under-performers (top 10)', 'uhc_index']:.0f} (under)
- **DTP3 immunization**: {comparison.loc['Over-performers (top 10)', 'dtp3']:.0f}% vs {comparison.loc['Under-performers (top 10)', 'dtp3']:.0f}%
- **Skilled birth attendance**: {comparison.loc['Over-performers (top 10)', 'skilled_birth']:.0f}% vs {comparison.loc['Under-performers (top 10)', 'skilled_birth']:.0f}%
- **Physicians per 1,000**: {comparison.loc['Over-performers (top 10)', 'physicians']:.1f} vs {comparison.loc['Under-performers (top 10)', 'physicians']:.1f}

Over-performers consistently have better health service coverage, particularly immunization and skilled birth attendance.

## A caveat on "beating expectations"

Modelled estimates and data quality may partly explain why some countries appear to perform better than expected. Countries with stronger vital registration systems produce more accurate mortality data; countries relying on survey-based estimates carry wider uncertainty bands. Residuals from a single regression should be read as suggestive, not definitive.

## What it means for ISS

The pattern suggests that health system coverage -- not just income -- matters for child survival. If kiosks can improve access to immunization tracking and prenatal care, they may help countries move toward the over-performer profile.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/03_positive_deviance).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 03 complete.")

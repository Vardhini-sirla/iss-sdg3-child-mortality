"""
Story 07 -- What Kind of Access Matters?
Latest-year cross-section: log U5MR ~ each service indicator separately and
together, all controlling for log GDP pc. Standardised coefficients, robust SEs.
Chart: coefficient plot with 95% CIs.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "src"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
from story_common import (
    load_access, load_countries, fetch_wb_indicator,
    C, FIGSIZE, DPI, style_ax, add_source, save_chart, make_cover, SOURCE
)

OUT = pathlib.Path(__file__).resolve().parent
print("Story 07: What Kind of Access Matters?")

# -- 1. Load data -----------------------------------------------------------
access = load_access()
countries = load_countries()

dtp3 = fetch_wb_indicator("SH.IMM.IDPT", "dtp3")
sba = fetch_wb_indicator("SH.STA.BRTC.ZS", "skilled_birth")

dtp3_latest = dtp3.dropna(subset=["dtp3"]).sort_values("year").groupby("iso3").last().reset_index()[["iso3", "dtp3"]]
sba_latest = sba.dropna(subset=["skilled_birth"]).sort_values("year").groupby("iso3").last().reset_index()[["iso3", "skilled_birth"]]

df = access[["iso3", "country", "u5mr", "gdp_pc", "uhc_index", "physicians"]].copy()
df = df.merge(dtp3_latest, on="iso3", how="left")
df = df.merge(sba_latest, on="iso3", how="left")

agg_isos = set(countries[countries["is_aggregate"].astype(bool)]["iso3"])
df = df[~df["iso3"].isin(agg_isos)].copy()
df = df[(df["u5mr"] > 0) & (df["gdp_pc"] > 0)].copy()

df["log_u5mr"] = np.log(df["u5mr"])
df["log_gdp"] = np.log(df["gdp_pc"])

# Standardise predictors for comparable coefficients
service_vars = ["uhc_index", "dtp3", "skilled_birth", "physicians"]
for var in service_vars:
    col = df[var].dropna()
    if len(col) > 0:
        df[f"{var}_z"] = (df[var] - col.mean()) / col.std()
    else:
        df[f"{var}_z"] = np.nan

df["log_gdp_z"] = (df["log_gdp"] - df["log_gdp"].mean()) / df["log_gdp"].std()

# -- 2. Individual regressions + combined ----------------------------------
results = []

# Individual: log_u5mr ~ service_z + log_gdp_z
for var in service_vars:
    sub = df.dropna(subset=[f"{var}_z", "log_gdp_z", "log_u5mr"])
    if len(sub) < 20:
        continue
    X = sm.add_constant(sub[[f"{var}_z", "log_gdp_z"]])
    model = sm.OLS(sub["log_u5mr"], X).fit(cov_type="HC1")
    coef = model.params[f"{var}_z"]
    ci = model.conf_int(alpha=0.05).loc[f"{var}_z"]
    p = model.pvalues[f"{var}_z"]
    results.append({
        "variable": var,
        "model": "individual",
        "coef": coef,
        "ci_lo": ci[0],
        "ci_hi": ci[1],
        "p": p,
        "n": len(sub),
        "r2": model.rsquared,
    })

# Combined: all services + log_gdp_z
z_vars = [f"{v}_z" for v in service_vars]
sub_all = df.dropna(subset=z_vars + ["log_gdp_z", "log_u5mr"])
if len(sub_all) >= 20:
    X_all = sm.add_constant(sub_all[z_vars + ["log_gdp_z"]])
    model_all = sm.OLS(sub_all["log_u5mr"], X_all).fit(cov_type="HC1")
    for var in service_vars:
        vz = f"{var}_z"
        coef = model_all.params[vz]
        ci = model_all.conf_int(alpha=0.05).loc[vz]
        p = model_all.pvalues[vz]
        results.append({
            "variable": var,
            "model": "combined",
            "coef": coef,
            "ci_lo": ci[0],
            "ci_hi": ci[1],
            "p": p,
            "n": len(sub_all),
            "r2": model_all.rsquared,
        })

rdf = pd.DataFrame(results)

# Format p-values following the rule: write p<0.001, never p=0.000
def fmt_p(p):
    if p < 0.001:
        return "p<0.001"
    return f"p={p:.3f}"

rdf["p_fmt"] = rdf["p"].apply(fmt_p)

print("\n  Regression results:")
for _, row in rdf.iterrows():
    print(f"  {row['model']:10s} | {row['variable']:15s} | coef={row['coef']:.3f} | {row['p_fmt']} | n={row['n']}")

# -- 3. Coefficient plot with 95% CIs -------------------------------------
fig, ax = plt.subplots(figsize=FIGSIZE)

# Plot individual models
indiv = rdf[rdf["model"] == "individual"].sort_values("coef")
comb = rdf[rdf["model"] == "combined"].sort_values("coef")

y_labels = []
y_pos = []
colors_list = []

offset = 0
for i, (_, row) in enumerate(indiv.iterrows()):
    pos = offset + i * 2
    y_pos.append(pos)
    y_labels.append(f"{row['variable']} (individual, n={row['n']})")
    color = C["primary"] if row["p"] < 0.05 else C["grey"]
    colors_list.append(color)
    ax.plot([row["ci_lo"], row["ci_hi"]], [pos, pos], color=color, linewidth=2)
    ax.scatter(row["coef"], pos, s=80, color=color, zorder=5, edgecolors="white")
    ax.text(row["ci_hi"] + 0.02, pos, f"{row['coef']:.2f} ({row['p_fmt']})",
            fontsize=8, va="center", color=color)

offset = len(indiv) * 2 + 1
ax.axhline(offset - 0.5, color=C["grid"], linewidth=1)

for i, (_, row) in enumerate(comb.iterrows()):
    pos = offset + i * 2
    y_pos.append(pos)
    y_labels.append(f"{row['variable']} (combined, n={row['n']})")
    color = C["accent"] if row["p"] < 0.05 else C["grey"]
    colors_list.append(color)
    ax.plot([row["ci_lo"], row["ci_hi"]], [pos, pos], color=color, linewidth=2)
    ax.scatter(row["coef"], pos, s=80, color=color, zorder=5, edgecolors="white")
    ax.text(row["ci_hi"] + 0.02, pos, f"{row['coef']:.2f} ({row['p_fmt']})",
            fontsize=8, va="center", color=color)

ax.axvline(0, color=C["dark"], linewidth=1, linestyle="--", alpha=0.5)
ax.set_yticks(y_pos)
ax.set_yticklabels(y_labels, fontsize=8)
ax.set_xlabel("Standardised coefficient (effect on log U5MR, controlling for log GDP pc)")

style_ax(ax, "Which Health Services Predict Lower Child Mortality?\n"
             "(Standardised coefficients, robust SEs, 95% CI)")
add_source(fig)
save_chart(fig, OUT / "access_matters.png")

# -- 4. Cover & key finding ------------------------------------------------
# Find the strongest individual predictor
strongest = indiv.loc[indiv["coef"].abs().idxmax()]
strongest_var = strongest["variable"]

make_cover(
    strongest_var.replace("_", " ").title(),
    f"strongest predictor of lower child mortality after controlling for income",
    OUT / "medium_cover.png"
)

key_finding = (
    f"{strongest_var.replace('_', ' ').title()} is the strongest individual predictor of "
    f"lower under-5 mortality after controlling for income (coef={strongest['coef']:.3f}, "
    f"{strongest['p_fmt']}, n={strongest['n']}). "
    f"Kiosks should prioritise services linked to this indicator."
)
print(f"\n  KEY FINDING: {key_finding}")

# -- 5. Results table -------------------------------------------------------
res_table = rdf[["variable", "model", "coef", "ci_lo", "ci_hi", "p_fmt", "n", "r2"]].copy()
res_table.columns = ["Variable", "Model", "Coef", "CI Low", "CI High", "p-value", "n", "R-sq"]
res_table = res_table.round(3)

# -- 6. story.md -----------------------------------------------------------
story_md = f"""# Story 07 -- What Kind of Access Matters?

## Decision question
Which services predict lower child mortality once income is accounted for?

## Why it matters
If kiosks can only offer a few services, knowing which health system features independently predict lower mortality helps prioritise what those services should be.

## Data
- Latest-year cross-section: U5MR, GDP per capita, UHC index, DTP3 immunization, skilled birth attendance, physicians per 1,000
- All indicators standardised (z-scored) for comparable coefficients

## Method
OLS regressions of log(U5MR) on each service indicator individually and all together, all controlling for log GDP per capita. Robust (HC1) standard errors. Report standardised coefficients, 95% CIs, and n per model.

## Key finding
{key_finding}

## Regression results

{res_table.to_markdown(index=False)}

## Recommendation
Kiosks should prioritise services linked to {strongest_var.replace('_', ' ')}: this indicator has the strongest independent association with child survival after accounting for national income.

## Limitations
- Cross-sectional OLS cannot establish causation; unobserved confounders may bias coefficients.
- Service indicators are measured with varying coverage and lag across countries.
- The combined model drops countries missing any indicator, reducing sample size and potentially introducing selection bias.
- Standardised coefficients compare within-sample variation; they do not indicate the feasibility or cost of a one-SD improvement.
"""

with open(OUT / "story.md", "w", encoding="utf-8") as f:
    f.write(story_md)
print("  Saved: story.md")

# -- 7. article.md ---------------------------------------------------------
article_md = f"""---
title: "Which Health Services Save the Most Children? A Regression After Controlling for Income"
subtitle: "Standardised coefficients reveal what kiosks should prioritise"
tags: [Child Mortality, SDG 3, Health Services, Regression, International Development]
---

Richer countries have lower child mortality. Everyone knows that. The harder question is: once you account for income, which health services independently predict better outcomes?

I ran this analysis during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The question was directly practical: if ISS deploys AI health kiosks with limited service capacity, what should those kiosks do?

## The approach

I regressed log(under-5 mortality rate) on four service indicators -- UHC index, DTP3 immunization coverage, skilled birth attendance, and physicians per 1,000 -- each separately and all together, always controlling for log GDP per capita. All predictors were standardised so their coefficients are directly comparable.

## What I found

![Coefficient plot](access_matters.png)

{key_finding}

The coefficient plot shows the standardised effect size for each indicator, with 95% confidence intervals. Blue/orange markers with intervals that do not cross zero are statistically significant; grey markers are not.

## What it means for kiosks

The strongest predictor points to the service category kiosks should prioritise. If, for example, immunization coverage is the strongest independent predictor, kiosks should focus on vaccine scheduling, reminder systems, and cold-chain monitoring. If skilled birth attendance dominates, kiosks should emphasise prenatal screening and safe-delivery referral.

## Caveats

Cross-sectional regression cannot prove causation. A strong coefficient on immunization does not mean that vaccinating one more child will reduce mortality by exactly that amount -- it means that countries with higher coverage tend to have lower mortality, even after adjusting for wealth. Unobserved factors (governance quality, conflict, climate) may confound the association.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/07_access_matters).
"""

with open(OUT / "article.md", "w", encoding="utf-8") as f:
    f.write(article_md)
print("  Saved: article.md")

print("\nStory 07 complete.")

---
title: "More Births or Slower Progress? Decomposing Africa's Rising Share of Child Deaths"
subtitle: "A shift-share analysis reveals why Sub-Saharan Africa now dominates the global under-5 mortality burden"
tags: [Child Mortality, SDG 3, Shift-Share, Sub-Saharan Africa, International Development]
---

Sub-Saharan Africa's share of global under-5 deaths rose from 40.7% in 2000 to 60.3% in 2024. That is a 19.7 percentage-point increase in a quarter century. The region now accounts for the majority of all child deaths worldwide.

But why? Is it because SSA has more births, or because mortality is declining more slowly? I used a shift-share decomposition to find out, during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS).

## The approach

I built two counterfactual scenarios, plus an interaction term:

1. **Hold births constant**: What if SSA's births had stayed at their 2000 level, but mortality declined as it actually did? This isolates the rate-of-decline effect (+9.5 pp).
2. **Hold rate constant**: What if SSA's mortality rate had stayed at its 2000 level, but births grew as they actually did? This isolates the birth-growth effect (+35.6 pp).
3. **Interaction**: The two effects are not independent -- rising births amplify the impact of slower decline and vice versa. This interaction term (-25.4 pp) ensures the components sum exactly to the total change of +19.7 pp.

## What I found

![Waterfall decomposition](root_cause.png)

The waterfall shows all three components. The slower rate of mortality decline contributed +9.5 pp, birth growth contributed +35.6 pp, and the interaction of the two added -25.4 pp.

SSA's mortality rate fell by 52.7% between 2000 and 2024, while the rest of the world managed 62.4%. That gap, compounded over decades, is the primary driver.

## What it means for ISS

If the goal is to reduce SSA's outsized share of child deaths, health interventions that accelerate the rate of decline are most important. AI health kiosks positioned to improve immunization, prenatal care, and newborn screening could directly target this rate gap.

That said, birth growth and its interaction with the rate gap are not negligible. Reproductive health services and family planning remain important complements to child survival programmes.

## What I am unsure about

Births are approximated from the ratio of deaths to mortality rates, not from actual birth registration. This introduces circular dependency in the estimates. Regional aggregates mask enormous within-SSA variation -- Nigeria and the Democratic Republic of Congo together account for a large share of SSA's burden.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/05_root_cause).

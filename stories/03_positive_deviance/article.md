---
title: "Which Countries Beat the Odds on Child Survival?"
subtitle: "An income-adjusted ranking reveals where health systems punch above their weight -- and where they fall short"
tags: [Child Mortality, SDG 3, Positive Deviance, Regression, International Development]
---

Richer countries have lower child mortality. That much is obvious. But how much of the variation does income actually explain -- and what about the countries that do better or worse than their wealth would predict?

I explored this question during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS), using a simple but revealing technique: regress log(under-5 mortality) on log(GDP per capita) and study the residuals.

## The approach

A log-log regression of U5MR on GDP per capita across 194 countries yields an R-squared of 0.75. That means income explains about 75% of the variation. The other 25% is where the action is.

Countries with the most negative residuals -- those whose child mortality is much lower than their income would predict -- are the over-performers. Countries with the most positive residuals are the under-performers.

## What I found

![Positive deviance scatter plot](positive_deviance.png)

The top over-performers include Belarus, North Macedonia, Montenegro, Sri Lanka, Burundi. The top under-performers include Equatorial Guinea, Guyana, Dominica, Dominican Republic, Palau.

What separates the two groups? I compared medians across four health-system indicators:

- **UHC index**: 71 (over) vs 73 (under)
- **DTP3 immunization**: 89% vs 90%
- **Skilled birth attendance**: 100% vs 98%
- **Physicians per 1,000**: 2.9 vs 1.3

Over-performers consistently have better health service coverage, particularly immunization and skilled birth attendance.

## A caveat on "beating expectations"

Modelled estimates and data quality may partly explain why some countries appear to perform better than expected. Countries with stronger vital registration systems produce more accurate mortality data; countries relying on survey-based estimates carry wider uncertainty bands. Residuals from a single regression should be read as suggestive, not definitive.

## What it means for ISS

The pattern suggests that health system coverage -- not just income -- matters for child survival. If kiosks can improve access to immunization tracking and prenatal care, they may help countries move toward the over-performer profile.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/03_positive_deviance).

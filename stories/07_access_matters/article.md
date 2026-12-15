---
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

Uhc Index is the strongest individual predictor of lower under-5 mortality after controlling for income (coef=-0.365, p<0.001, n=192). Kiosks should prioritise services linked to this indicator.

The coefficient plot shows the standardised effect size for each indicator, with 95% confidence intervals. Blue/orange markers with intervals that do not cross zero are statistically significant; grey markers are not.

## What it means for kiosks

The strongest predictor points to the service category kiosks should prioritise. If, for example, immunization coverage is the strongest independent predictor, kiosks should focus on vaccine scheduling, reminder systems, and cold-chain monitoring. If skilled birth attendance dominates, kiosks should emphasise prenatal screening and safe-delivery referral.

## Caveats

Cross-sectional regression cannot prove causation. A strong coefficient on immunization does not mean that vaccinating one more child will reduce mortality by exactly that amount -- it means that countries with higher coverage tend to have lower mortality, even after adjusting for wealth. Unobserved factors (governance quality, conflict, climate) may confound the association.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/07_access_matters).

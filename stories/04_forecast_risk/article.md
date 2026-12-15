---
title: "Which Countries Will Miss the Child Mortality Target? A Rolling-ARR Forecast"
subtitle: "2,000 simulations per country reveal the probability landscape for SDG 3.2.1"
tags: [Child Mortality, SDG 3, Forecasting, Monte Carlo, International Development]
---

The SDG target is clear: no country should have an under-5 mortality rate above 25 per 1,000 live births by 2030. But how likely is each country to miss it?

I built a Monte Carlo forecasting model during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). For each of 66 countries currently above 25/1,000, I sampled from that country's own history to generate a distribution of possible 2030 outcomes.

## The approach

For each country, I computed all rolling 5-year annual rates of reduction (ARR) from the 2000-2024 mortality series. This gives a distribution of improvement speeds that the country has actually demonstrated. Then for each of 2,000 draws, I sampled one ARR and projected the current rate forward to 2030.

This replaced an earlier residual-bootstrap method that produced overconfident intervals. The problem: UN IGME mortality series are smoothed model estimates, not raw data. Resampling residuals from a smooth curve produces artificially tight bands. The rolling-ARR approach captures genuine variation in improvement pace across different periods.

## What I found

![Forecast risk intervals](forecast_risk.png)

Of 66 countries above 25/1,000 with sufficient rolling-ARR data, 53 have a >90% probability of missing the SDG target by 2030, 5 are at risk (50-90%), and 8 are likely on track (<50%). An additional 130 countries have already achieved the target (latest U5MR <= 25). Method: for each country, 2,000 draws sampled from its own rolling 5-year ARRs (2000-2024, >= 3 windows required), projected to 2030.

The chart shows the 20 countries with probabilities closest to 50% -- the swing group. Each horizontal line shows the median projection (dot), 80% interval (thick bar), and 95% interval (thin line). Red countries have a greater than 50% chance of missing the target; green are more likely to make it.

## What it means for ISS

The 53 "almost certain miss" countries need structural change, not marginal acceleration. The 5 "at risk" countries are where targeted intervention -- including AI health kiosks -- could tip the balance. The 130 countries already below 25 show that the target is achievable.

## What I am unsure about

Rolling ARRs assume that a country's past range of improvement speeds bounds its future. But conflicts, pandemics, or policy breakthroughs can produce rates of change outside the historical range. Countries with sparse data (fewer than 3 rolling windows) are excluded, which may omit some of the most fragile states.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/04_forecast_risk).

---
title: "Which Countries Will Miss the Child Mortality Target? A Bootstrap Forecast"
subtitle: "2,000 simulations per country reveal the probability landscape for SDG 3.2.1"
tags: [Child Mortality, SDG 3, Forecasting, Bootstrap, International Development]
---

The SDG target is clear: no country should have an under-5 mortality rate above 25 per 1,000 live births by 2030. But how likely is each country to miss it?

I built a bootstrap forecasting model during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). For each of 196 countries, I fit a log-linear trend to mortality data from 2010 onward, then resampled the residuals 2,000 times to generate a distribution of possible 2030 outcomes.

## The approach

A log-linear model assumes that mortality declines at a roughly constant percentage rate each year -- a reasonable first approximation supported by the global trend. The bootstrap adds uncertainty by reshuffling the year-to-year noise, producing not a single point forecast but a range.

For each draw, I ask: does the projected 2030 rate exceed 25? The share of draws that say "yes" is the probability of missing the target.

## What I found

![Forecast risk intervals](forecast_risk.png)

Of 196 countries with sufficient trend data, 59 have a >90% probability of missing the SDG 25/1,000 target by 2030, 0 are at risk (50-90%), and 137 are likely on track (<50%).

The chart shows the 20 countries with probabilities closest to 50% -- the swing group. Each horizontal line shows the median projection (dot), 80% interval (thick bar), and 95% interval (thin line). Red countries have a greater than 50% chance of missing the target; green are more likely to make it.

## What it means for ISS

The 59 "almost certain miss" countries need structural change, not marginal acceleration. The 0 "at risk" countries are where targeted intervention -- including AI health kiosks -- could tip the balance. These are the countries where the investment case is strongest, because a modest improvement in the rate of decline could move them from miss to hit.

## What I am unsure about

Log-linear extrapolation assumes a steady trend, but pandemics, conflicts, and policy changes can cause sharp breaks. Bootstrap residuals assume independent errors, so autocorrelation (momentum in improvements or stalls) may be underestimated. And the underlying mortality data are modelled estimates for many countries, adding a layer of uncertainty the bootstrap does not capture.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/04_forecast_risk).

---
title: "How Many Children Could Be Saved? Sizing the Under-5 Mortality Gap"
subtitle: "12.2 million avoidable deaths in 6 years -- and 10 countries hold the key"
tags: [Child Mortality, SDG 3, Impact Analysis, Data Analysis, International Development]
---

12.2 million. That is how many children under 5 could survive between 2025 and 2030 if every off-track country reached the SDG target of 25 deaths per 1,000 live births.

That number comes from a projection I built during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The question was simple: how big is the gap between where countries are headed and where they need to be?

## The approach

For each country, I computed the annual rate of reduction (ARR) from the under-5 mortality rate since 2015, then projected that rate forward to 2030. Any year where the projected rate exceeds 25 per 1,000 represents avoidable deaths.

To convert rates into lives, I multiplied by the number of births each year. I held births constant at their latest level -- a simplification, but one that keeps the estimate conservative in countries with declining birth rates and slightly optimistic in countries with rising births.

## What I found

![Top 10 countries by avoidable deaths](impact_sizing.png)

The top 10 countries account for 75% of the total avoidable deaths. The cumulative share line on the chart shows how quickly the burden concentrates.

Under a sensitivity analysis varying births by +/-10%, the total ranges from 11.0M to 13.5M -- the order of magnitude is robust.

## What it means for ISS

This number is both a tragedy and an opportunity. It tells funders that the prize for reaching the SDG target is measured in millions of lives, not thousands. And it tells programme designers that most of the impact is concentrated in a handful of countries.

The question is not whether intervention is worth it -- it plainly is. The question is whether the interventions (including AI health kiosks) can accelerate the ARR enough to close the gap in the remaining years.

## What I am unsure about

Birth rates are changing, and in some countries they are rising faster than expected. The ARR projection assumes steady decline, but pandemics, conflicts, and economic shocks can stall or reverse progress. This estimate is a scenario, not a forecast.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/02_impact_sizing).

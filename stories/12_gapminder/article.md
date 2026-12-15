---
title: "The Gapminder View of Child Mortality: Income, Deaths, and the Stubborn Gap"
subtitle: "An animated bubble chart shows which countries are stuck above the SDG target"
tags: [Data Visualization, Gapminder, Child Mortality, SDG 3, Interactive Charts]
---

In 2024, 63 of 188 countries remain above the SDG target of 25 per 1,000 live births, spanning a wide range of income levels.

I built this Gapminder-style visualization during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The chart animates over two decades, showing how countries have moved along the income-mortality curve.

## Why this chart

A static scatter of GDP vs mortality is informative but lifeless. Animation reveals trajectories: which countries are racing downward (rapid improvement), which are drifting slowly, and which are stuck. The bubble size adds a third dimension -- births -- that shows where the burden is concentrated.

## Design choices

Both axes are log-scaled because the relationship between income and mortality is approximately log-linear, and the data span orders of magnitude. Without log scales, low-income countries would be crushed into one corner.

The horizontal red line at 25 per 1,000 is the SDG target. Everything above that line is a country that needs to accelerate. The eye naturally tracks whether bubbles are crossing the line or stalling above it.

## How to read it

Press play. Most countries move rightward (income growth) and downward (mortality decline). Countries in the upper-left quadrant -- low income, high mortality -- are the ones where intervention is most needed. Watch for Sub-Saharan African countries (red) that move right but barely move down: income is rising but mortality is not declining proportionally.

**[Open the live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/12_gapminder.html)**

## What I am unsure about

GDP per capita is a crude proxy for the resources available to a health system. Some countries with modest GDP have strong public health infrastructure; others with higher GDP have deeply unequal access. The bubble size (births) is approximated from the ratio of deaths to mortality rates, which introduces circular dependency.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/12_gapminder).

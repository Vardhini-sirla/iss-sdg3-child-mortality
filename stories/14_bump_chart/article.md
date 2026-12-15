---
title: "Who Leads and Who Falls Behind: A Regional Mortality Bump Chart"
subtitle: "Tracking which regions rank highest on child mortality from 2000 to 2024"
tags: [Data Visualization, Bump Chart, Child Mortality, SDG 3, Interactive Charts]
---

Sub-Saharan Africa has held the highest median under-5 mortality throughout 2000-2024. The largest rank shift was Europe & Central Asia (1 positions).

I built this bump chart during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). It is the simplest way to answer a deceptively complex question: how have regional mortality rankings changed over time?

## Why a bump chart

Line charts of absolute rates show that all regions improved. But they do not easily show whether regions are converging, diverging, or trading places. A bump chart strips away the absolute values and focuses on relative position -- who is ahead, who is behind, and who crossed whom.

## Design choices

Each line represents a region, ranked by its median under-5 mortality rate. I used the median rather than the mean to avoid letting a few extreme countries (e.g., Somalia within Sub-Saharan Africa) dominate the regional score.

Colours are distinct per region, and direct labels at both ends of each line eliminate the need for a legend. The result is a chart that can be understood in seconds.

## How to read it

The top of the chart (rank 1) is the worst-performing region. Lines that stay flat indicate stable rankings. Crossovers indicate a rank swap. If you see two lines crossing, it means one region overtook another.

**[Open the live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/14_bump_chart.html)**

## What I am unsure about

Regional medians mask enormous within-region variation. Sub-Saharan Africa includes both Rwanda (a dramatic improver) and Somalia (consistently high). The bump chart tells you about the typical country in each region, not the best or worst.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/14_bump_chart).

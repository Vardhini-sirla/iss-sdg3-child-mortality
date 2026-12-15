---
title: "Every Country's Child Mortality Progress in One Chart"
subtitle: "A dumbbell plot of 2000 vs today reveals who is on track -- and who is not"
tags: [Data Visualization, Dumbbell Chart, Child Mortality, SDG 3, Interactive Charts]
---

96% of 196 countries improved their U5MR since 2000, but 61 remain off track for the SDG target of 25 per 1,000.

I built this chart during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). It is one of the simplest and most informative visualizations in this project: one row per country, two dots showing where they started and where they are now.

## Why a dumbbell

A dumbbell chart answers two questions at once: how much did each country improve, and are they above or below the target? Bar charts can show one or the other, but dumbbells show both simultaneously.

## Design choices

Countries are grouped by region and sorted by their latest U5MR within each group. Off-track countries get red dots; on-track get green. The vertical dashed line at 25 per 1,000 is the SDG target -- everything to the right of that line needs further progress.

## How to read it

Look for long horizontal lines (big improvements) and short ones (stalled progress). Countries with red endpoints that sit far to the right of the 25-line are the highest-priority cases.

**[Open the live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/13_progress_dots.html)**

## What I am unsure about

The chart excludes countries without 2000 data, which may bias toward countries with better monitoring. Absolute change can be misleading: a country that dropped from 200 to 100 has made huge progress but is still far from the target. Percentage change would tell a different story.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/13_progress_dots).

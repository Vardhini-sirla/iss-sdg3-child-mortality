---
title: "How Many Children Could Be Saved? Sizing the Under-5 Mortality Gap"
subtitle: "Two scenarios bracket the prize: 1.2M to 12.2M avoidable deaths in 6 years"
tags: [Child Mortality, SDG 3, Impact Analysis, Data Analysis, International Development]
---

How many children under 5 could survive between 2025 and 2030 if the world got serious about the SDG target of 25 deaths per 1,000 live births? The answer depends on what "getting serious" means, so I built two scenarios during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS).

## Two scenarios

**Scenario A (upper bound):** Every off-track country drops to 25/1,000 starting in 2025. This is the theoretical maximum — 12.2 million avoidable deaths. It represents the full cost of inaction.

**Scenario B (realistic):** Off-track countries accelerate their rate of decline to the 75th percentile of all countries (3.5%/yr) — the pace already achieved by good performers. This yields 1.2 million avoidable deaths.

## What I found

![Two scenarios for avoidable deaths](impact_sizing.png)

The top 10 countries in the upper-bound scenario account for 75% of the total avoidable deaths. The concentration is similar in the realistic scenario — the same high-burden countries dominate both lists.

Under a sensitivity analysis varying births by +/-10%, the upper bound ranges from 11.0M to 13.5M and the realistic scenario from 1.1M to 1.4M.

## What it means for ISS

Even the realistic scenario — asking lagging countries to match what good performers already achieve — saves millions of lives. This frames the kiosk deployment decision: the prize is large, it is concentrated in a handful of countries, and the benchmark is not hypothetical but already demonstrated by peers.

## What I am unsure about

Birth rates are changing, and in some countries they are rising faster than expected. The ARR projection assumes steady decline, but pandemics, conflicts, and economic shocks can stall or reverse progress. The p75 ARR benchmark may be optimistic for fragile states facing structural barriers. These estimates are scenarios, not forecasts.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/02_impact_sizing).

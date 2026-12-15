---
title: "Where Should AI Health Kiosks Go First? A Data-Driven Shortlist"
subtitle: "Scoring 193 countries on child mortality burden, access gap, and trajectory to find the 5 that need it most"
tags: [Child Mortality, SDG 3, AI Health, Data Analysis, International Development]
---

If you had five kiosks and 196 countries, where would you put them?

That is the question I set out to answer during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). We focus on SDG 3.2.1 -- the under-5 mortality rate. The global data covers 193 countries, but donor budgets cover far fewer. So I built a scoring framework to narrow the field.

## The approach

I combined three dimensions into a single priority score:

1. **Burden** -- how many children under 5 die each year. A rate of 50 per 1,000 in a country with 2 million births is a bigger absolute crisis than 80 per 1,000 in a country with 100,000 births.
2. **Access gap** -- 100 minus the WHO Universal Health Coverage index. A wider gap signals weaker health systems where kiosks could fill a real void.
3. **Trajectory** -- the projected 2030 U5MR based on the annual rate of reduction since 2015. Countries that are off track to reach 25 per 1,000 need intervention before the window closes. To prevent noisy two-point projections from dominating, countries with fewer than 3 observations or a span under 4 years receive the median projection.

Each dimension was min-max normalised to a 0-1 scale, then combined with weights of 50% burden, 30% access gap, and 20% trajectory. I re-ran the ranking under three alternative weightings to check robustness.

## What I found

![Top 15 countries by priority score](prioritization.png)

Under 3 of 4 weighting schemes, Congo, Dem. Rep., Nigeria, Niger, Chad, India consistently rank in the top 5 priority countries for AI Health Kiosk deployment.

The chart shows the top 15 countries by baseline score, with the robust top 5 highlighted in orange. The inset table shows how often each country appears in the top 5 across all four weighting schemes.

What makes this list robust is that the same countries keep surfacing regardless of whether you emphasise sheer death counts, weak health systems, or worsening trajectories. That is not always the case -- some high-burden countries have adequate health systems, and some countries with the worst access have small populations.

## Why each country is here

- **Congo, Dem. Rep.**: large access gap (59); off-track trajectory (proj. 88.3/1,000 by 2030)
- **Nigeria**: high burden (855676 deaths); large access gap (53); off-track trajectory (proj. 114.2/1,000 by 2030)
- **Niger**: large access gap (61); off-track trajectory (proj. 101.9/1,000 by 2030)
- **Chad**: large access gap (74); off-track trajectory (proj. 80.7/1,000 by 2030)
- **India**: high burden (615030 deaths)

## What it means for ISS

If ISS launches a first-phase kiosk deployment, these 5 countries are the defensible starting point. Each one scores high on burden *and* at least one access or trajectory dimension.

But a priority score is a starting line, not a finish line. The next step is a facility-level needs assessment in each country, because the score tells you *where* to look, not *where to place the hardware*. A country that ranks high on the access gap, for instance, may need kiosks in rural health posts rather than urban clinics.

## What I am unsure about

Under-5 death counts are modelled estimates in most high-burden countries, not vital registration. The UHC index is a composite that may mask within-country variation. The score also does not factor in existing health infrastructure, government capacity, or political feasibility -- all of which matter for deployment.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/01_prioritization).

# Story 13 -- Progress Dot Plot

## What it shows
A dumbbell chart showing every country's under-5 mortality rate in 2000 and the latest year, grouped by region, sorted by latest U5MR. Off-track countries are highlighted in red; a vertical line marks the SDG target of 25.

## Design decisions
- **Chart type**: Dumbbell / dot plot -- shows magnitude of change per country while enabling cross-country comparison.
- **Grouping**: By World Bank region, so regional patterns are visible.
- **Colour**: Green for on-track, red for off-track countries. Grey dots for the 2000 baseline.
- **Target line**: Vertical at 25 per 1,000. Countries whose latest dot is to the right are still above target.

## Key insight
96% of 196 countries improved their U5MR since 2000, but 61 remain off track for the SDG target of 25 per 1,000.

## How to read it
Each row is a country. The left dot (grey/blue) is the 2000 U5MR; the right dot is the latest year. The line connecting them shows progress. If the right dot is red, the country is off track for 2030.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/13_progress_dots.html)**

## Limitations
- Countries missing 2000 data are excluded.
- Dumbbell length represents absolute change, not percentage change; large drops from a high baseline may still leave a country far from the target.

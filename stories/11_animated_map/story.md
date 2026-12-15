# Story 11 -- Animated Map

## What it shows
A choropleth of under-5 mortality rates (SDG 3.2.1) for every reporting country, animated from 2000 to 2024. Hover reveals U5MR, under-5 deaths, and 2030 on-track status. The static version shows four snapshot years as regional bar charts.

## Design decisions
- **Chart type**: Choropleth map -- geographic patterns (regional clustering, missing data) are invisible in bar charts or tables.
- **Colour**: Sequential YlOrRd with a fixed 0-150 range across all years, so colour meaning is stable over time.
- **Encoding**: Colour encodes U5MR; hover provides deaths and 2030 status without cluttering the map.
- **What I removed**: Country borders are thin and muted; no legend title.
- **Static fallback**: Small-multiples of regional medians rather than a static map.

## Key insight
The median country U5MR fell from 31 to 15 per 1,000 between 2000 and 2024; 96% of the 196 countries with data in both years improved.

## How to read it
Press play or drag the slider to watch the global child mortality landscape evolve. Dark red = high U5MR (>100); pale yellow = low (<20). Grey countries have no data for that year. Hover any country for details.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/11_animated_map.html)**

## Limitations
- Countries without data appear grey, which can be mistaken for low mortality.
- Choropleth area is proportional to land mass, not births -- small high-mortality countries are hard to see.
- The fixed colour range (0-150) compresses variation at the low end.

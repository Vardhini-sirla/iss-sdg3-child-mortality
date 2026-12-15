# Story 14 -- Bump Chart

## What it shows
A bump chart ranking World Bank regions by their median under-5 mortality rate each year from 2000 to 2024. Direct labels identify each region.

## Design decisions
- **Chart type**: Bump chart -- designed specifically for ranking changes over time.
- **Metric**: Median U5MR across countries in each region (more robust than mean to outliers).
- **Colour**: Distinct colour per region, matching the project palette.
- **Direct labels**: At both ends of each line, eliminating the need for a separate legend.

## Key insight
Sub-Saharan Africa has held the highest median under-5 mortality throughout 2000-2024. The largest rank shift was Europe & Central Asia (1 positions).

## How to read it
Rank 1 (top) = highest mortality. Lines that stay flat indicate stable rankings; crossovers indicate a rank change. The steeper the slope, the more dramatic the shift.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/14_bump_chart.html)**

## Limitations
- Regions contain very different numbers of countries; a median over 48 Sub-Saharan African countries vs 3 North American countries is not an apples-to-apples comparison.
- Regional boundaries are World Bank definitions; some are heterogeneous (e.g., "Middle East & North Africa" includes very different countries).

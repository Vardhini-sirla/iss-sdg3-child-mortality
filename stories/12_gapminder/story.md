# Story 12 -- Gapminder Bubble Chart

## What it shows
A Gapminder-style animated scatter: GDP per capita (x, log) vs under-5 mortality rate (y, log), with bubble size proportional to births and colour by region. A horizontal reference line marks the SDG target of 25 per 1,000.

## Design decisions
- **Chart type**: Animated scatter -- shows the income-mortality relationship evolving over time.
- **Log scales**: Both axes are log-scaled because the GDP-mortality relationship is approximately log-linear and the data span orders of magnitude.
- **Bubble size**: Proportional to births (not population), because births are the denominator for mortality rates.
- **Colour**: By World Bank region, matching the project's existing palette.
- **Target line**: Horizontal at 25, the SDG 3.2.1 target. Countries above this line are off track.

## Key insight
In 2024, 63 of 188 countries remain above the SDG target of 25 per 1,000 live births, spanning a wide range of income levels.

## How to read it
Press play to watch countries move from 2000 to 2024. Most countries drift left-to-right (GDP growth) and downward (mortality decline). Countries stuck in the upper-left quadrant (low income, high mortality) are the ones that need the most help.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/12_gapminder.html)**

## Limitations
- Births are approximated from deaths / (rate / 1,000), not from actual birth records.
- GDP per capita does not capture inequality within countries.
- Log-log scales compress visual differences at the extremes.

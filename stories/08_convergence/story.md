# Story 08 -- Convergence

## Decision question
Are high-mortality countries catching up?

## Why it matters
If high-mortality countries are converging toward the global average, existing efforts may be working. If they are diverging, targeted intervention is more urgent.

## Data
- Under-5 mortality rate (SH.DYN.MORT), 2000-2024
- 196 countries with 3+ data points spanning 4+ years since 2015

## Method
1. **Beta convergence**: Regress the annual rate of reduction (ARR, 2015-latest) on log(U5MR in 2015). A positive slope means countries starting higher are declining faster.
2. **Sigma convergence**: Track the standard deviation of log(U5MR) across countries over time. A declining trend means the distribution is narrowing.

## Key finding
Beta convergence: countries with higher 2015 U5MR show faster annual rates of reduction (slope=0.49, p=0.002). Sigma convergence: the spread of log(U5MR) is narrowing at 0.0021 per year. High-mortality countries are catching up.

## So what / recommendation
The convergence pattern is encouraging but insufficient to close the gap by 2030. Targeted support for the slowest-improving countries remains essential.

## Limitations
- ARR assumes log-linear decline; countries with non-monotonic trends may be mischaracterised.
- Sigma convergence is affected by country composition changes (data availability varies by year).
- Countries with fewer than 3 data points are excluded, which may bias toward countries with better monitoring.

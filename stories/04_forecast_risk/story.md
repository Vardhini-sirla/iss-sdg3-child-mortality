# Story 04 -- Forecast Risk

## Decision question
Which countries risk missing the SDG 25/1,000 target by 2030?

## Why it matters
Identifying countries with the highest probability of missing the target helps ISS and partners prioritise resources where the gap is largest and intervention is most urgent.

## Data
- Under-5 mortality rate (SH.DYN.MORT), 2010-2024
- 196 countries with 3+ data points spanning 4+ years

## Method
Per country:
1. Fit a log-linear trend: log(U5MR) = a + b * year, using data from 2010 to latest.
2. Bootstrap residuals (2,000 draws) to generate a distribution of 2030 projections.
3. P(miss) = share of bootstrap draws where projected 2030 U5MR > 25.
4. Classify: almost certain miss (P > 90%), at risk (50-90%), likely on track (P < 50%).
5. Trend requires 3+ observations spanning 4+ years; countries with less are excluded.

## Key finding
Of 196 countries with sufficient trend data, 59 have a >90% probability of missing the SDG 25/1,000 target by 2030, 0 are at risk (50-90%), and 137 are likely on track (<50%).

## Risk classification

| Class | Count |
|-------|------:|
| Almost certain miss (>90%) | 59 |
| At risk (50-90%) | 0 |
| Likely on track (<50%) | 137 |

## So what / recommendation
Focus intensive support on the 59 "almost certain miss" countries. The 0 "at risk" countries represent the swing group where targeted intervention (including AI health kiosks) could tip the balance.

## Limitations
- Log-linear extrapolation assumes a steady trend; actual progress may accelerate or stall.
- Bootstrap residuals assume independent, identically distributed errors; autocorrelation may understate uncertainty.
- Countries with fewer than 3 data points are excluded, which may omit some fragile states.
- Under-5 mortality data are modelled estimates in many countries, adding uncertainty not captured by the bootstrap.

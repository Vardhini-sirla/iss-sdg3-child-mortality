# Story 04 -- Forecast Risk

## Decision question
Which countries risk missing the SDG 25/1,000 target by 2030?

## Why it matters
Identifying countries with the highest probability of missing the target helps ISS and partners prioritise resources where the gap is largest and intervention is most urgent.

## Data
- Under-5 mortality rate (SH.DYN.MORT), 2000-2024
- 66 countries above 25/1,000 with 3+ rolling-ARR windows
- 130 countries already below 25/1,000 (reported separately)

## Method
Per country (latest U5MR > 25):
1. Compute all rolling 5-year annual rates of reduction (ARR) from the 2000-2024 series.
2. Require >= 3 valid ARR windows (ensures enough variation to sample from).
3. For each of 2,000 Monte Carlo draws, sample one ARR from that country's own distribution and project forward to 2030.
4. P(miss) = share of draws where projected 2030 U5MR > 25.
5. Classify: almost certain miss (P > 90%), at risk (50-90%), likely on track (P < 50%).
6. Countries already at or below 25/1,000 are excluded from the risk classification and reported as "already achieved".

## Key finding
Of 66 countries above 25/1,000 with sufficient rolling-ARR data, 53 have a >90% probability of missing the SDG target by 2030, 5 are at risk (50-90%), and 8 are likely on track (<50%). An additional 130 countries have already achieved the target (latest U5MR <= 25). Method: for each country, 2,000 draws sampled from its own rolling 5-year ARRs (2000-2024, >= 3 windows required), projected to 2030.

## Risk classification

| Class | Count |
|-------|------:|
| Almost certain miss (>90%) | 53 |
| At risk (50-90%) | 5 |
| Likely on track (<50%) | 8 |
| Already achieved (<=25) | 130 |

## Why we changed from residual bootstrap

An earlier version of this analysis used residual bootstrap on a log-linear trend (2010-2024). That method understated uncertainty because UN IGME mortality series are smoothed (model-based estimates, not raw vital registration). Resampling residuals from a smooth series produces artificially narrow confidence intervals, making the forecast appear more certain than it is.

The rolling-ARR method captures genuine variation in the pace of improvement across different periods within each country's history, producing wider and more honest intervals.

## So what / recommendation
Focus intensive support on the 53 "almost certain miss" countries. The 5 "at risk" countries represent the swing group where targeted intervention (including AI health kiosks) could tip the balance.

## Limitations
- Rolling ARRs assume that the range of past improvement rates is representative of future possibilities; structural breaks (conflict, pandemic) may fall outside this range.
- Countries with fewer than 3 rolling windows are excluded, which may omit some fragile states with sparse data.
- Under-5 mortality data are modelled estimates in many countries, adding uncertainty not fully captured by this method.
- Countries already below 25 could regress, but this analysis does not model backsliding.

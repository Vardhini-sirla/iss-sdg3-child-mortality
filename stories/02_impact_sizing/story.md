# Story 02 -- Impact Sizing

## Decision question
How many under-5 deaths would be avoided 2025-2030 if off-track countries reached 25 per 1,000?

## Why it matters
The SDG 3.2.1 target is 25 per 1,000 live births by 2030. Knowing the total avoidable burden helps ISS communicate the stakes and size programmes appropriately.

## Data
- Under-5 mortality rate (SH.DYN.MORT) 2015-2024
- Crude birth rate (SP.DYN.CBRT.IN) and total population (SP.POP.TOTL), latest year held constant
- 65 off-track countries with sufficient data

## Method
1. Compute annual rate of reduction (ARR) from 2015 to latest year per country (requires 3+ observations spanning 4+ years).
2. Compute the 75th-percentile ARR across all 196 countries with data: **3.5%/yr**.
3. Births = crude birth rate / 1,000 x population (latest year, held constant).
4. **Scenario A (upper bound)**: every off-track country at 25/1,000 from 2025. Avoided deaths = sum(max(0, projected - 25)/1,000 x births) across years.
5. **Scenario B (realistic)**: off-track countries accelerate to the p75 ARR. Avoided deaths = improvement vs own trajectory, floored at 25.
6. Sensitivity: births +/-10%.

## Key finding
Upper bound: 12.2M under-5 deaths avoidable 2025-2030 if every off-track country instantly reached 25/1,000 (top 10 hold 75%). Realistic scenario: 1.2M avoidable if off-track countries accelerated to the 75th-percentile ARR (3.5%/yr). Sensitivity (births +/-10%): upper bound 11.0M-13.5M, realistic 1.1M-1.4M.

## Supporting results (upper bound, top 10)

| Country            |   Latest U5MR |   Births (M) |   Avoided Deaths (thousands) |
|:-------------------|--------------:|-------------:|-----------------------------:|
| Nigeria            |         115.6 |         7.56 |                       4071.6 |
| Congo, Dem. Rep.   |          89.7 |         4.47 |                       1711.9 |
| Pakistan           |          56   |         6.89 |                       1037.9 |
| Niger              |         110.7 |         1.12 |                        540.7 |
| Sudan              |          61.6 |         1.66 |                        358.3 |
| Ethiopia           |          44.5 |         4.16 |                        340   |
| Chad               |          97.3 |         0.88 |                        328.8 |
| Somalia, Fed. Rep. |         101.1 |         0.8  |                        317.1 |
| Mozambique         |          59.4 |         1.28 |                        223.8 |
| Madagascar         |          62.4 |         1.01 |                        220.9 |

## Scenario comparison

| Scenario | Total avoidable deaths | Sensitivity (births +/-10%) |
|----------|----------------------:|----------------------------|
| A: Upper bound (at 25 from 2025) | 12.2M | 11.0M - 13.5M |
| B: Realistic (p75 ARR = 3.5%/yr) | 1.2M | 1.1M - 1.4M |

## So what / recommendation
The upper bound (12.2M) represents the maximum prize; the realistic scenario (1.2M) shows what is achievable by bringing lagging countries up to what good performers already manage. Even the realistic estimate is in the millions, confirming that targeted intervention in off-track countries offers enormous impact.

## Limitations
- Birth rates and population are held constant at their latest values; in reality both are changing.
- ARR extrapolation assumes a constant rate of decline; actual progress may accelerate or stall.
- Under-5 death counts are modelled estimates (UN IGME), not vital registration, in most high-burden countries.
- The 25/1,000 target is treated as achievable for all countries; some may face structural barriers.
- The p75 ARR benchmark assumes off-track countries can match the pace of better-performing peers, which may be optimistic for some fragile states.

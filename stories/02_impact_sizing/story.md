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
2. Project forward each year 2025-2030 using ARR.
3. Births = crude birth rate / 1,000 x population (latest year, held constant).
4. Avoided deaths per year = max(0, projected_rate - 25) / 1,000 x births.
5. Total = sum across all years and off-track countries.
6. Sensitivity: births +/-10%.

## Key finding
An estimated 12.2 million under-5 deaths could be avoided between 2025 and 2030 if every off-track country reached 25 per 1,000 live births. The top 10 countries account for 75% of the total. Sensitivity: 11.0M to 13.5M under births +/-10%.

## Supporting results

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

## Sensitivity analysis
Under a +/-10% change in births (the main demographic uncertainty), the total ranges from 11.0M to 13.5M.

## So what / recommendation
The avoidable burden is concentrated: the top 10 countries account for 75% of avoidable deaths. Targeting kiosk deployment and health interventions in these countries would maximise impact per dollar.

## Limitations
- Birth rates and population are held constant at their latest values; in reality both are changing.
- ARR extrapolation assumes a constant rate of decline; actual progress may accelerate or stall.
- Under-5 death counts are modelled estimates (UN IGME), not vital registration, in most high-burden countries.
- The 25/1,000 target is treated as achievable for all countries; some may face structural barriers that make this unrealistic without sustained investment.

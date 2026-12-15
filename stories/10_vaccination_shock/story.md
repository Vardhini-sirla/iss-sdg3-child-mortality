# Story 10 -- Vaccination Shock

## Decision question
Did COVID disrupt childhood vaccination, and has it recovered?

## Why it matters
Vaccination is one of the most cost-effective child survival interventions. If COVID disrupted coverage and recovery is incomplete, the mortality gains of the past decade are at risk -- especially in countries already off track for SDG 3.2.1.

## Data
- DTP3 coverage (SH.IMM.IDPT): 193 countries in balanced panel (2019, 2021, 2023)
- Measles 1st dose (SH.IMM.MEAS): 193 countries in balanced panel
- Off-track countries from SDG 3.2.1 projections
- **Note:** 79 World Bank aggregates (regions, income groups, "World") were excluded using country metadata; all counts reflect sovereign countries only.

## Method
1. Exclude all World Bank aggregates (region/income-group/world rows) using the `is_aggregate` flag in country metadata.
2. Build balanced panels: countries with data in all three target years (2019, 2021, 2023).
3. Compare 2021 to 2019 (the drop) and 2023 to 2019 (recovery).
4. A country has "recovered" if its 2023 coverage >= 2019 coverage.
5. Cross-reference with off-track countries for SDG 3.2.1.

## Key finding
COVID disrupted childhood vaccination in countries worldwide: 119/193 countries saw DTP3 coverage drop by 2021 (World Bank aggregates excluded — counts reflect sovereign countries only). By 2023, 47% had recovered to 2019 levels. For measles, 38% recovered. 31 off-track countries (for SDG 3.2.1) remain below 2019 DTP3 levels.

## Recovery summary

| Vaccine | Balanced n (countries) | Dropped by 2021 | Recovered by 2023 | Still below |
|---------|------------------------|------------------|-------------------|-------------|
| DTP3 | 193 | 119 | 47% | 103 |
| Measles | 193 | 124 | 38% | 119 |

## Off-track countries still below 2019 vaccination levels
- DTP3: 31 off-track countries remain below
- Measles: 33 off-track countries remain below

## So what / recommendation
Countries that are both off track on child mortality and have not recovered pre-COVID vaccination levels represent a double jeopardy. Kiosks in these countries should include vaccination reminders, tracking, and referral as a core service.

## Limitations
- Balanced panels exclude countries missing any of the three target years, which may bias toward better-reporting countries.
- Coverage rates are administrative estimates that can overcount (denominator issues) or undercount (missed campaigns).
- The 2023 endpoint may not reflect the latest situation; some countries may have recovered since.

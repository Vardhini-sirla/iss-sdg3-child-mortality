# Story 03 -- Positive Deviance

## Decision question
Which countries beat mortality expectations given their income level?

## Why it matters
If some countries achieve lower child mortality than their GDP predicts, understanding what they do differently can guide kiosk programming and policy recommendations. Over-performers may have health system features worth replicating.

## Data
- Latest-year cross-section: U5MR (SH.DYN.MORT), GDP per capita (NY.GDP.PCAP.CD)
- UHC index (WHO GHO), DTP3 immunization (SH.IMM.IDPT), skilled birth attendance (SH.STA.BRTC.ZS), physicians per 1,000 (SH.MED.PHYS.ZS)
- 194 countries in the regression

## Method
OLS: log(U5MR) ~ log(GDP per capita). Residuals identify over-performers (negative = lower mortality than expected) and under-performers (positive). Compare medians of health service indicators across the two groups.

## Key finding
Income explains 75% of cross-country variation in under-5 mortality (R² = 0.75). Over-performers have median UHC index of 71 vs 73 for under-performers. However, modelled estimates and data quality differences may partly explain some countries appearing to 'beat' expectations.

## Over-performers (top 5)
Belarus, North Macedonia, Montenegro, Sri Lanka, Burundi

## Under-performers (top 5)
Equatorial Guinea, Guyana, Dominica, Dominican Republic, Palau

## Service indicator comparison

|                           |   uhc_index |   dtp3 |   skilled_birth |   physicians |
|:--------------------------|------------:|-------:|----------------:|-------------:|
| Over-performers (top 10)  |          71 |     89 |            99.5 |          2.9 |
| Under-performers (top 10) |          73 |     90 |            98.3 |          1.3 |
| All countries             |          72 |     91 |            98.2 |          1.6 |

## Caveat
Countries that appear to "beat" expectations may benefit from more complete vital registration, different estimation methods, or small-population effects. Modelled estimates (UN IGME) carry uncertainty that is not reflected in point-estimate residuals. These results suggest -- but do not prove -- a health-system advantage.

## So what / recommendation
Investigate the health policies of the top over-performers, particularly their immunization coverage and skilled birth attendance rates. These may point to specific kiosk services (e.g., vaccine scheduling, prenatal screening) that contribute most to survival gains.

## Limitations
- Cross-sectional OLS cannot establish causation.
- GDP per capita does not capture inequality; a high national average can mask rural poverty.
- UHC index and physician density have sparse coverage in some low-income countries.
- Residuals are sensitive to outliers and to the functional form of the GDP-mortality relationship.

# Story 09 -- Girls vs Boys

## Decision question
Where are girls dying at unexpectedly high rates?

## Why it matters
Boys have a biological disadvantage in early life, so a female/male U5MR ratio below 1.0 is expected. Countries where this ratio approaches or exceeds 1.0 may have factors -- gender discrimination in healthcare access, nutrition, or care-seeking behaviour -- that disproportionately harm girls.

## Data
- Under-5 mortality rate by sex (SH.DYN.MORT.FE, SH.DYN.MORT.MA), 2000-latest
- 196 countries with sex-disaggregated data

## Method
1. Compute female/male U5MR ratio per country for the latest available year and for 2000.
2. Flag countries where the ratio >= 1.0 (girls dying at equal or higher rates) or where the ratio exceeds the global median by more than 1.5 * IQR.
3. Expected biological range: approximately 0.83-0.91 (boys have 10-20% higher neonatal vulnerability).

## Key finding
Boys biologically have higher under-5 mortality (expected F/M ratio ~0.83-0.91). In the latest data, 1 countries show a ratio >= 1.0 (girls dying at equal or higher rates than boys), and 8 total are flagged for possible excess female mortality. Note: biological expectations, modelled estimates, and data quality differences mean these flags require careful interpretation, not automatic attribution to gender discrimination.

## Flagged countries (top 10 by ratio)
India, British Virgin Islands, Bahrain, West Bank and Gaza, Niger, Japan, Saudi Arabia, Nigeria

## Trend
Median change in F/M ratio from 2000 to latest: -0.005. 82 countries worsened (ratio increased), 113 improved.

## Important caveats
- **Biological expectation**: Boys naturally have higher mortality, especially in the neonatal period. A ratio near 0.87 is biologically normal, not evidence of gender bias against boys.
- **Data quality**: Both estimates are modelled (UN IGME) and their ratio inherits compounded uncertainty. Small differences may be within the margin of error.
- **Interpretation**: A ratio >= 1.0 is a flag for investigation, not proof of discrimination. It could reflect data quality issues, small-population noise, or genuine gender disparities in healthcare access.

## Limitations
- Modelled estimates carry uncertainty not visible in point ratios.
- Within-country variation (by wealth, urban/rural, ethnicity) is not captured.
- The biological "expected" range is approximate and varies by context.

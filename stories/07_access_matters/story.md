# Story 07 -- What Kind of Access Matters?

## Decision question
Which services predict lower child mortality once income is accounted for?

## Why it matters
If kiosks can only offer a few services, knowing which health system features independently predict lower mortality helps prioritise what those services should be.

## Data
- Latest-year cross-section: U5MR, GDP per capita, UHC index, DTP3 immunization, skilled birth attendance, physicians per 1,000
- All indicators standardised (z-scored) for comparable coefficients

## Method
OLS regressions of log(U5MR) on each service indicator individually and all together, all controlling for log GDP per capita. Robust (HC1) standard errors. Report standardised coefficients, 95% CIs, and n per model.

## Key finding
Uhc Index is the strongest individual predictor of lower under-5 mortality after controlling for income (coef=-0.365, p<0.001, n=192). Kiosks should prioritise services linked to this indicator.

## Regression results

| Variable      | Model      |   Coef |   CI Low |   CI High | p-value   |   n |   R-sq |
|:--------------|:-----------|-------:|---------:|----------:|:----------|----:|-------:|
| uhc_index     | individual | -0.365 |   -0.496 |    -0.234 | p<0.001   | 192 |  0.778 |
| dtp3          | individual | -0.112 |   -0.194 |    -0.03  | p=0.008   | 192 |  0.754 |
| skilled_birth | individual | -0.197 |   -0.293 |    -0.101 | p<0.001   | 188 |  0.753 |
| physicians    | individual | -0.3   |   -0.448 |    -0.152 | p<0.001   | 192 |  0.778 |
| uhc_index     | combined   | -0.219 |   -0.389 |    -0.049 | p=0.012   | 186 |  0.794 |
| dtp3          | combined   | -0.041 |   -0.116 |     0.033 | p=0.279   | 186 |  0.794 |
| skilled_birth | combined   | -0.051 |   -0.167 |     0.064 | p=0.381   | 186 |  0.794 |
| physicians    | combined   | -0.257 |   -0.409 |    -0.105 | p<0.001   | 186 |  0.794 |

## Recommendation
Kiosks should prioritise services linked to uhc index: this indicator has the strongest independent association with child survival after accounting for national income.

## Limitations
- Cross-sectional OLS cannot establish causation; unobserved confounders may bias coefficients.
- Service indicators are measured with varying coverage and lag across countries.
- The combined model drops countries missing any indicator, reducing sample size and potentially introducing selection bias.
- Standardised coefficients compare within-sample variation; they do not indicate the feasibility or cost of a one-SD improvement.

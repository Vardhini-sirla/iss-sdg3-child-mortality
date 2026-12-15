# Story 01 -- Kiosk Prioritization

## Decision question
If ISS can fund AI Health Kiosks in only 5 countries, which 5 save the most children?

## Why it matters
Donor budgets are finite. Placing kiosks where the burden is highest, access is weakest, and the trajectory is worsening maximises the number of children's lives saved per dollar spent.

## Data
- Under-5 deaths (SH.DTH.MORT) from World Bank / UN IGME, 2000-2024
- UHC service coverage index (WHO GHO)
- Under-5 mortality rate (SH.DYN.MORT) for ARR-based 2030 projections
- 193 countries with complete data for all three scoring components

## Method
Three dimensions scored per country:
1. **Burden** -- latest under-5 deaths (SH.DTH.MORT)
2. **Access gap** -- 100 minus WHO UHC service coverage index
3. **Trajectory** -- projected 2030 U5MR from 2015-2024 annual rate of reduction. Countries with fewer than 3 observations or a data span shorter than 4 years receive the median projection to avoid unreliable extremes.

Each dimension min-max normalised 0-1. Baseline weighting: 50% burden, 30% access gap, 20% trajectory.
Robustness: re-ranked under three alternative weightings (burden-heavy 70/15/15, access-heavy 20/50/30, trajectory-heavy 20/30/50). A country is "robust" if it appears in the top 5 under at least 3 of 4 schemes.

## Key finding
Under 3 of 4 weighting schemes, Nigeria, Niger, Congo, Dem. Rep., Chad, India consistently rank in the top 5 priority countries for AI Health Kiosk deployment.

## Why each country is here
- **Nigeria**: high burden (855676 deaths); large access gap (53); off-track trajectory (proj. 114.2/1,000 by 2030)
- **Niger**: large access gap (61); off-track trajectory (proj. 101.9/1,000 by 2030)
- **Congo, Dem. Rep.**: large access gap (59); off-track trajectory (proj. 88.3/1,000 by 2030)
- **Chad**: large access gap (74); off-track trajectory (proj. 80.7/1,000 by 2030)
- **India**: high burden (615030 deaths)

## Supporting results

| Country                  |   Under-5 Deaths |   Access Gap |   Projected 2030 U5MR |   Score |
|:-------------------------|-----------------:|-------------:|----------------------:|--------:|
| Nigeria                  |           855676 |           53 |                 114.2 |     0.9 |
| Congo, Dem. Rep.         |           385039 |           59 |                  88.3 |     0.6 |
| India                    |           615030 |           31 |                  19.1 |     0.5 |
| Niger                    |           118445 |           61 |                 101.9 |     0.5 |
| Chad                     |            78958 |           74 |                  80.7 |     0.5 |
| Somalia, Fed. Rep.       |            78271 |           70 |                  83.7 |     0.5 |
| Pakistan                 |           381586 |           44 |                  46.2 |     0.5 |
| Ethiopia                 |           181228 |           67 |                  34.8 |     0.4 |
| Madagascar               |            61923 |           67 |                  60.5 |     0.4 |
| Guinea                   |            44394 |           57 |                  80   |     0.4 |
| Central African Republic |            20555 |           61 |                  76.6 |     0.4 |
| Benin                    |            35304 |           62 |                  63.2 |     0.4 |
| Mali                     |            68264 |           59 |                  55.6 |     0.4 |
| Sudan                    |           101879 |           52 |                  60.4 |     0.4 |
| Afghanistan              |            77768 |           58 |                  43.2 |     0.3 |

## So what / recommendation
Deploy the first phase of AI Health Kiosks in these 5 countries. Each scores high on burden *and* at least one access or trajectory dimension. Begin with a facility-level needs assessment in each before selecting kiosk locations.

## Trend-data filter
To avoid unreliable projections, countries with fewer than 3 U5MR observations since 2015 or a data span shorter than 4 years receive the median projected 2030 U5MR (12.3) instead of their raw projection. 0 countries were affected.

## Robustness check
The robust shortlist survives 3 of 4 weighting schemes. Only when access or trajectory is weighted at 50% do 1-2 countries rotate in/out -- the core set is stable.

## Limitations
- Under-5 death counts are modelled estimates (UN IGME), not vital registration, in most high-burden countries.
- UHC index is a composite that may mask within-country variation.
- ARR extrapolation assumes constant rate of decline; real progress may accelerate or stall.
- The scoring does not account for existing health infrastructure, government capacity, or political feasibility.

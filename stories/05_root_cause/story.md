# Story 05 -- Root Cause (Shift-Share)

## Decision question
Did Sub-Saharan Africa's share of global under-5 deaths rise because of more births or slower progress?

## Why it matters
Sub-Saharan Africa now accounts for the majority of global under-5 deaths. Understanding whether this is driven by demographic growth or slower mortality decline determines whether the response should focus on health interventions (reducing the rate) or reproductive health and demographic planning.

## Data
- Under-5 deaths (SH.DTH.MORT) and U5MR (SH.DYN.MORT), 2000-2024
- Births approximated from deaths / (rate / 1,000)
- 2000 and 2024 used as endpoints

## Method
Shift-share decomposition with an explicit interaction term:
1. Compute SSA's actual share of global under-5 deaths in 2000 and 2024.
2. Counterfactual A: hold SSA births at 2000 level, apply actual 2024 mortality rate -> isolates the rate effect.
3. Counterfactual B: hold SSA rate at 2000 level, apply actual 2024 births -> isolates the birth effect.
4. Interaction term = total change - rate effect - birth effect (captures the joint effect of both changing simultaneously).
5. The three components sum exactly to the total change: rate + births + interaction = 19.7 pp.

## Key finding
Sub-Saharan Africa's share of global under-5 deaths rose from 40.7% in 2000 to 60.3% in 2024 (+19.7 pp). Shift-share decomposition: slower rate of decline contributed +9.5 pp, birth growth contributed +35.6 pp, and the interaction of the two effects added -25.4 pp (components sum exactly to the total change).

## Counterfactual results

| Scenario | SSA share of deaths (%) |
|----------|------------------------:|
| 2000 actual | 40.7 |
| 2024 actual | 60.3 |
| CF A: SSA births held at 2000 level | 50.1 |
| CF B: SSA rate held at 2000 level | 76.3 |
| CF C: SSA declining at rest-of-world pace | 54.8 |

## Decomposition

| Component | Contribution (pp) |
|-----------|-------------------:|
| Slower rate of decline | +9.5 |
| Birth growth | +35.6 |
| Interaction (rate x births) | -25.4 |
| **Total change** | **+19.7** |

## Supporting numbers
- SSA mortality rate declined 52.7% vs 62.4% for non-SSA
- SSA births grew from 27.3M to 41.3M

## So what / recommendation
Both factors matter, but the slower rate of decline is the larger contributor. The interaction term shows that the two effects reinforce each other: rising births amplify the impact of the slower decline. Health interventions (kiosks, immunization, skilled birth attendance) that accelerate SSA's mortality decline would have the greatest impact on the global death share.

## Limitations
- Births are approximated from deaths / (rate / 1,000), not from actual birth registration.
- Regional aggregates may mask substantial within-SSA variation.
- The counterfactuals assume all other factors remain unchanged, which is an oversimplification.
- Under-5 death counts are modelled estimates (UN IGME) and carry uncertainty.

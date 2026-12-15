# Decision Stories Plan

Ten decision-focused analyses + five visualization stories for the ISS SDG 3.2.1 child mortality project.

| # | Slug | Decision question / visualization | Status |
|---|------|-----------------------------------|--------|
| 1 | 01_prioritization | If ISS can fund AI Health Kiosks in only 5 countries, which 5 save the most children? | DONE |
| 2 | 02_impact_sizing | How many under-5 deaths would be avoided 2025-2030 if off-track countries reached 25/1,000? | DONE |
| 3 | 03_positive_deviance | Which countries beat mortality expectations given their income level? | DONE |
| 4 | 04_forecast_risk | Which countries risk missing the SDG 25/1,000 target by 2030? | DONE |
| 5 | 05_root_cause | Did Sub-Saharan Africa's share of deaths rise because of more births or slower progress? | DONE |
| 6 | 06_targeting | Should kiosks focus on newborns or older children? | DONE |
| 7 | 07_access_matters | Which services predict lower child mortality once income is accounted for? | DONE |
| 8 | 08_convergence | Are high-mortality countries catching up? | DONE |
| 9 | 09_girls_vs_boys | Where are girls dying at unexpectedly high rates? | DONE |
| 10 | 10_vaccination_shock | Did COVID disrupt childhood vaccination, and has it recovered? | DONE |
| 11 | 11_animated_map | Animated choropleth of under-5 mortality by country, 2000-2024 | DONE |
| 12 | 12_gapminder | Gapminder bubble chart: GDP vs U5MR vs births | DONE |
| 13 | 13_progress_dots | Every country's 2000-2024 dumbbell, grouped by region | DONE |
| 14 | 14_bump_chart | Regions ranked by U5MR each year | DONE |
| 15 | 15_where_children_die | Waffle of share of global under-5 deaths by region, 2000 vs 2024 | DONE |

## Structure

Each story lives in `stories/NN_slug/` and contains:
- `analysis.py` -- reproducible analysis script
- One or more chart PNGs (spec-defined)
- `medium_cover.png` -- 1200x675 header image
- `story.md` -- structured decision brief
- `article.md` -- Medium-ready draft (700-900 words)

Shared helpers: `src/story_common.py`

## Session log

- **Session 1** (2026-12-14): Stories 1-15 complete.
- **Session 2** (2026-12-15): Fixed stories 02, 04, 05, 10. Key findings (updated):
  1. Niger, Nigeria, Congo DR, Chad, India rank top 5 for kiosk deployment under 3+ weighting schemes
  2. 1.2M-12.2M under-5 deaths avoidable 2025-2030 (realistic p75-ARR to upper bound); top 10 hold 75%
  3. Income explains 75% of U5MR variation (R²=0.75); over-performers have higher UHC and physician density
  4. 53 countries >90% probability of missing target; 130 already achieved; 5 at risk (rolling-ARR method)
  5. SSA's death share rose 40.7% to 60.3%; slower decline (+9.5 pp), birth growth (+35.6 pp), interaction (-25.4 pp)
  6. Neonatal share rose from 48.6% to 53.1%; first 28 days becoming dominant risk window
  7. UHC index is strongest predictor of lower mortality after controlling for income (coef=-0.365, p<0.001)
  8. Beta convergence confirmed (slope=0.49, p=0.002); sigma narrowing at 0.0021/yr
  9. 1 country with F/M ratio >= 1.0; 8 total flagged for possible excess female mortality
  10. 119/193 countries saw DTP3 drop by 2021; only 47% recovered by 2023; 31 off-track still below (aggregates excluded)
  11. Animated map: 96% of 196 countries improved U5MR since 2000; median fell 31 to 15/1,000
  12. Gapminder: 63/188 countries still above 25/1,000 target in 2024
  13. Progress dots: 96% improved but 61 remain off track
  14. Bump chart: Sub-Saharan Africa held rank 1 (highest mortality) throughout 2000-2024
  15. Waffle: SSA's share rose from 41% to 60% even as total deaths halved (10.1M to 4.9M)

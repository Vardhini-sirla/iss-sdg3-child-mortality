---
title: "Did COVID Break Childhood Vaccination? And Has It Recovered?"
subtitle: "A balanced-panel analysis of DTP3 and measles coverage across 193 countries"
tags: [Child Mortality, SDG 3, Vaccination, COVID-19, International Development]
---

When COVID-19 hit, health systems pivoted to pandemic response. Routine childhood vaccination -- the kind that prevents diphtheria, pertussis, tetanus, and measles -- took a back seat. The question now is whether the damage has been repaired.

I analysed this during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS), using three snapshot years: 2019 (pre-COVID baseline), 2021 (expected trough), and 2023 (latest available). All counts below reflect sovereign countries only -- World Bank aggregates (regions, income groups, "World") are excluded.

## The drop

Of 193 countries in the balanced DTP3 panel, 119 saw coverage fall between 2019 and 2021. For measles, 124 out of 193 dropped.

## The recovery

By 2023, 47% of countries had recovered their DTP3 coverage to at least the 2019 level. For measles, the recovery rate was 38%.

![Vaccination shock and recovery](vaccination_shock.png)

The dumbbell chart shows the trajectory for the countries with the largest drops. Blue dots mark 2019 levels; red X marks the 2021 trough; green dots mark 2023 recovery, orange where recovery is incomplete.

## The double jeopardy

31 countries that are off track for the SDG 3.2.1 child mortality target also remain below their 2019 DTP3 coverage. These countries face a double challenge: rising mortality risk compounded by weakened immunization.

## What it means for kiosks

Kiosks deployed in these double-jeopardy countries should include vaccination tracking and reminder systems as a core function. The data suggest that recovery is not automatic -- it requires deliberate catch-up campaigns and sustained community engagement.

## What I am unsure about

Administrative coverage estimates are imperfect. Some countries overcount (using outdated population denominators); others undercount (missing informal or mobile populations). The balanced panel also excludes countries without data in all three years, which may disproportionately exclude fragile states where the vaccination shock was worst.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/10_vaccination_shock).

---
title: "Where Are Girls Dying at Unexpectedly High Rates?"
subtitle: "A sex-disaggregated analysis of under-5 mortality flags 8 countries for closer investigation"
tags: [Child Mortality, SDG 3, Gender, Data Analysis, International Development]
---

Boys are biologically more vulnerable in early life. Their higher neonatal mortality means that in most countries, the female/male under-5 mortality ratio falls between 0.83 and 0.91. When it rises above that range -- or above 1.0 -- something may be going wrong.

I explored this pattern during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The question is sensitive and the data must be handled carefully.

## The numbers

Across 196 countries with sex-disaggregated data, the global median F/M ratio is 0.832. That is within the expected biological range.

But 1 countries show a ratio of 1.0 or higher, meaning girls are dying at equal or higher rates than boys. A total of 8 countries are flagged when we also include those well above the global median.

## The chart

![Female/male ratio dot plot](girls_vs_boys.png)

Each dot is a country. The green band marks the expected biological range (0.83-0.91). The red dashed line marks parity (1.0). Countries to the right of the red line have higher female than male under-5 mortality.

## What this does and does not mean

A ratio above 1.0 is a flag, not a conviction. It could reflect:
- **Gender discrimination** in healthcare access, nutrition, or care-seeking behaviour
- **Data quality** issues -- both estimates are modelled, and their ratio compounds uncertainty
- **Small-population noise** in countries with few births

The flagged countries include India, British Virgin Islands, Bahrain, West Bank and Gaza, Niger, Japan, Saudi Arabia, Nigeria. Some of these are well-documented cases of excess female mortality. Others may be data artefacts.

## What it means for ISS

Kiosks deployed in flagged countries should include gender-sensitive screening protocols. If a kiosk detects that girls in a community are presenting later or less frequently than boys, that is a signal worth escalating.

But the data alone cannot tell us why the ratio is elevated. That requires local investigation.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/09_girls_vs_boys).

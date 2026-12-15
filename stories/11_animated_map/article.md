---
title: "Mapping Two Decades of Child Mortality: What 196 Countries Look Like in Motion"
subtitle: "An animated choropleth reveals where progress is real and where the burden persists"
tags: [Data Visualization, Choropleth Map, Child Mortality, SDG 3, Interactive Charts]
---

The median country U5MR fell from 31 to 15 per 1,000 between 2000 and 2024; 96% of the 196 countries with data in both years improved.

That is what an animated map of under-5 mortality rates reveals when you press play and watch two decades unfold. I built this visualization during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS).

## Why a map

The first version of this chart was a line chart of regional averages. It was accurate but lifeless. You could see that Sub-Saharan Africa had high mortality and Europe had low mortality, but you could not see the geography -- the clusters of red across West Africa, the sharp improvements in South Asia, the data gaps in conflict zones.

A choropleth brings geography back into the conversation. When a funder asks "where is the problem worst?", a map answers the question before you finish speaking.

## Design choices

The colour scale is sequential (YlOrRd) with a fixed range of 0 to 150 per 1,000 across all years. I tried a narrower range, but it clipped the worst-affected countries in 2000. The range is fixed so that 2020's colours mean the same thing as 2000's.

Hover shows under-5 deaths and 2030 on-track status without cluttering the map. The 2030 status badge gives each country an immediate "so what" -- is this a country where the trajectory is good enough?

## How to read it

Press play or drag the year slider. Dark red means U5MR above 100; pale yellow means below 20. Grey countries have no data for that year.

**[Open the live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/11_animated_map.html)**

Watch for three things: (1) the dramatic improvement in South and East Asia between 2000 and 2015; (2) the persistent red band across Sub-Saharan Africa; (3) the data gaps in conflict-affected states.

## What I am unsure about

Choropleth maps make large countries visually dominant. Russia looks enormous but has low child mortality; Nigeria is smaller on the map but has hundreds of thousands of under-5 deaths. I considered a cartogram but it is harder to read and less familiar.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/11_animated_map).

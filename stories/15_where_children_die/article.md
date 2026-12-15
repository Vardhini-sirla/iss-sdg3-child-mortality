---
title: "Where Children Die: A Shifting Map of Global Under-5 Mortality"
subtitle: "A waffle chart shows how Sub-Saharan Africa's share rose even as total deaths fell"
tags: [Data Visualization, Waffle Chart, Child Mortality, SDG 3, Interactive Charts]
---

Sub-Saharan Africa's share of global under-5 deaths rose from 41% in 2000 to 60% in 2024, even as the total fell from 10.1M to 4.9M.

That paradox -- progress in absolute terms, regression in relative terms -- is what this waffle chart makes visible. I built it during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS).

## Why a waffle

A pie chart could show the same percentages, but a waffle chart makes them countable. Each of the 100 squares represents 1% of global under-5 deaths. When you see the red squares multiply from one panel to the next, the shift in burden is unmistakable.

## Design choices

I placed 2000 and 2024 side by side with the same colour scheme. The total number of deaths is noted in the subtitle of each panel to remind the viewer that the absolute burden fell -- this chart shows share, not level.

## The story in the squares

In 2000, Sub-Saharan Africa accounted for about 41 of the 100 squares. By 2024, it occupied 60. Meanwhile, South Asia shrank substantially, reflecting rapid improvements in countries like India and Bangladesh.

This is not because Africa got worse in absolute terms -- under-5 mortality fell across the continent. But it fell faster everywhere else.

## What it means for ISS

If ISS wants to maximise the number of children's lives saved, the data point to Sub-Saharan Africa. The region now accounts for the majority of the global burden, and its share is growing even as the total shrinks. Kiosk deployment, training, and partnerships should be concentrated where the need is greatest.

## What I am unsure about

Regional aggregates hide enormous within-region variation. Within Sub-Saharan Africa, Nigeria and the Democratic Republic of Congo together account for a large fraction of the burden. The waffle chart does not show this concentration.

The full code and data are in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/15_where_children_die).

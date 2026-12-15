# Story 15 -- Where Children Die

## What it shows
A waffle chart (100 squares = 100% of global under-5 deaths) showing each region's share in 2000 and 2024. Each square represents 1% of the global total.

## Design decisions
- **Chart type**: Waffle / isotype chart -- makes percentages tangible by mapping them to discrete visual units.
- **Side by side**: 2000 and 2024 panels allow direct comparison of how the regional distribution shifted.
- **Colour**: One distinct colour per region, consistent across both panels.
- **What I removed**: Numbers are in the legend, not on each square, to avoid clutter.

## Key insight
Sub-Saharan Africa's share of global under-5 deaths rose from 41% in 2000 to 60% in 2024, even as the total fell from 10.1M to 4.9M.

## How to read it
Count the squares in each colour. Each square is 1% of global under-5 deaths for that year. The total grid size is the same (100 squares) even though the absolute number of deaths dropped dramatically -- the chart shows *share*, not *level*.

**[Live interactive version](https://vardhini-sirla.github.io/iss-sdg3-child-mortality/viz/15_where_children_die.html)**

## Limitations
- Waffle charts sacrifice precision for legibility; small regions may be under-represented by rounding.
- The "where" is regional, not subnational; within Sub-Saharan Africa, the burden is concentrated in a handful of countries.
- Equal-area squares can mislead if viewers interpret area as proportional to absolute deaths rather than share.

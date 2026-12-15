---
title: "Are High-Mortality Countries Catching Up? A Convergence Test"
subtitle: "Beta and sigma convergence reveal whether the global child mortality gap is closing"
tags: [Child Mortality, SDG 3, Convergence, Data Analysis, International Development]
---

Is the gap between the best and worst performers on child mortality closing? Or are some countries being left behind?

I tested this during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS), using two classic convergence tests from the economic growth literature.

## Beta convergence

If countries with higher initial mortality rates are declining faster, there is beta convergence. I regressed the annual rate of reduction (ARR) since 2015 on the log of the 2015 U5MR across 196 countries.

The slope is 0.49 (p=0.002). A positive slope confirms that countries starting with higher mortality are indeed declining faster -- but the question is whether the pace is fast enough.

## Sigma convergence

Beta convergence is necessary but not sufficient. The spread of outcomes also needs to narrow. I tracked the standard deviation of log(U5MR) across all countries from 2000 to the latest year.

The spread is narrowing at 0.0021 per year. Combined with the positive beta slope, this confirms genuine convergence.

![Convergence panels](convergence.png)

## What it means for ISS

Beta convergence: countries with higher 2015 U5MR show faster annual rates of reduction (slope=0.49, p=0.002). Sigma convergence: the spread of log(U5MR) is narrowing at 0.0021 per year. High-mortality countries are catching up.

Convergence does not mean equality is near. Even with positive convergence, the gap between the highest- and lowest-mortality countries remains enormous. The SDG target of 25 per 1,000 by 2030 requires acceleration, not just convergence.

## What I am unsure about

Country composition changes over time as data availability improves. This can affect sigma convergence independently of actual mortality changes. The ARR measure also masks non-linear trajectories -- a country that improved rapidly and then stalled would still show a moderate ARR.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/08_convergence).

---
title: "Newborns or Older Children? Where Kiosks Should Focus"
subtitle: "The neonatal share of under-5 deaths is rising, reshaping where health interventions matter most"
tags: [Child Mortality, SDG 3, Neonatal Health, Data Analysis, International Development]
---

As countries get better at preventing children from dying of diarrhoea, malaria, and pneumonia, a different challenge comes into focus: the first 28 days of life.

I explored this shift during my work as a Data Analytics & Research Intern at the International Sibling Society (ISS). The question was practical: if ISS deploys AI health kiosks, should they prioritise newborn-focused services or continue targeting older children?

## The numbers

The global median neonatal share of under-5 deaths rose from 48.6% in 2000 to 53.1% in 2024. This does not mean more newborns are dying -- it means post-neonatal deaths are falling faster, leaving the neonatal period as the dominant risk window.

## Regional variation

![Dumbbell chart by region](targeting.png)

The dumbbell chart shows how the neonatal share changed from 2000 to 2024 in each region. Regions that made the most progress on post-neonatal causes (immunization, water and sanitation, malaria control) now have the highest neonatal shares.

Sub-Saharan Africa still has a relatively lower neonatal share -- not because neonatal care is better, but because infectious diseases in the 1-59 month window remain a large killer.

## What it means for kiosks

The answer is not either/or -- it depends on context. In regions with high neonatal share, kiosks should prioritise prenatal screening, safe-delivery referral, and newborn danger-sign detection. In Sub-Saharan Africa, kiosks still need infectious-disease triage (fever, diarrhoea, respiratory symptoms) alongside neonatal services.

The data suggest a staged approach: start with the services that match the local mortality profile, and shift emphasis as the profile evolves.

## What I am unsure about

Both NMR and U5MR are modelled estimates, so their ratio inherits the uncertainties of both. Within-country variation (urban vs rural, wealth quintiles) may be as large as between-country variation, and kiosk placement should ultimately be informed by local data.

The full analysis, code, and data are available in [the GitHub repository](https://github.com/vardhini-sirla/iss-sdg3-child-mortality/tree/main/stories/06_targeting).

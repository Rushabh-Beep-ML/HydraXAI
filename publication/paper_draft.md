# HydraXAI: a reproducible geospatial workflow for studying historical floods in Kullu and Manali, Himachal Pradesh

**Rushabh Sunil Ahire** · Working draft · No empirical results yet

## Abstract
This draft describes a planned study relating dated historical flood reports in the Kullu and Manali subdistricts to
antecedent rainfall and terrain. No results are reported.

## 1. Introduction
Historical flood inventories in mountain regions record where floods were reported, not where they did not occur.
This limits supervised susceptibility modelling. The study asks: was rainfall before dated flood events unusual for
the same location and season?

## 2. Related work
To be written from sources read and verified by the author.

## 3. Study area
Kullu and Manali subdistricts, about 3,561 km² (official subdistrict boundary; area attribute discrepancy unresolved).
This is an administrative unit, not a hydrological catchment.

## 4. Data
- HiFlo-DAT: 128 events; 24 exact-date events from 2000–2020 in the prepared subset. Version and citation to be added.
- Copernicus GLO-30 DEM, tiles N31/E077 and N32/E077.
- CHIRPS v3 daily RNL (0.05 degrees, mm/day), doi:10.15780/G2JQ0P, CC-BY-4.0.

## 5. Methods (planned)
Event day and antecedent 3, 7, 14 and 30-day totals are sampled per event; incomplete windows stay missing. Totals will
be ranked against the same location and calendar window in other years, grouping events that share a storm.
Daily RNL values are disaggregated from pentadal totals and do not represent storm intensity.
DEM processing (analysis CRS EPSG:32643) requires renewed quality assurance before use.

## 6. Results
None yet.

## 7. Model development and explainability
Not undertaken: see `research/label_feasibility.md`.

## 8. Limitations
Incomplete and uneven reporting; positional uncertainty; coarse rainfall; small sample; association is not causation.

## 9. Conclusion
To follow results.

## References
To be completed after verification.

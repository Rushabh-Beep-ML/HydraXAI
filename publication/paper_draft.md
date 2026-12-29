# HydraXAI: was rainfall unusual before recorded floods in Kullu and Manali?

**Rushabh Sunil Ahire** · Working draft, 29 December 2026 · **No empirical results yet**

## 1. Abstract
We propose ranking rainfall before dated flood reports against the same location and season in other years. Results are pending.

## 2. Introduction
A historical inventory records where floods were reported, not where none occurred. This study therefore asks an
event-centred question rather than training a flood/non-flood classifier. It measures association, not cause or probability.

## 3. Literature review
HiFlo-DAT compiles 128 flood events at 59 locations in Kullu District for 1846–2020 from English-language documents
(Johnson et al., 2025). CHIRPS version 3 combines a climatology, thermal infrared satellite data and station observations
(Climate Hazards Center, 2026). A non-peer-reviewed preprint maps flash-flood susceptibility across Himachal Pradesh with
SAR-derived positives, sampled absences and a graph network (Sharma and Sharma, 2026). HydraXAI should not claim to be the
first machine-learning flood study of the region. Further review of rainfall-threshold and event-attribution work is pending.

## 4. Study area
Kullu and Manali subdistricts, about 3,561 km² (area attribute discrepancy unresolved); an administrative unit, not a catchment.

## 5. Datasets
HiFlo-DAT (a prepared subset of 24 exact-date events, 2000–2020); Copernicus GLO-30 DEM (N31/E077, N32/E077);
CHIRPS v3 daily RNL, 0.05°, doi:10.15780/G2JQ0P. Licence terms to be confirmed for the copy used.

## 6. Data preprocessing
Events must be checked to lie inside the two subdistricts, since HiFlo-DAT covers the whole district. Rainfall is sampled
at the cell containing each point; missing values stay missing. The DEM is mosaicked and bilinearly reprojected to
EPSG:32643 at 30 m.

## 7. Methodology
For each event: totals for the event day and the 3, 7, 15 and 30 preceding days. Reference windows end within ±7 days of
the same month-day in 1991–2020, excluding the event year. The percentile is the mid-rank share of reference windows below
the observed total; anomaly is observed minus reference mean. At least 20 complete years are required.
Reference windows overlap, so they are not independent samples.

## 8. Rainfall-event analysis
Pending. Events sharing a storm or cell will be grouped before any summary. No Kullu–Manali comparison until counts are known.

## 9. Terrain analysis
Pending: elevation, slope and aspect at event sites with positional category. No flow routing until the DEM is conditioned.

## 10. Statistical or machine-learning methodology
Descriptive percentiles only; no classifier (see `research/label_feasibility.md`).

## 11. Explainability
Not applicable without a fitted model. SHAP is not used.

## 12. Results
Pending.

## 13. Discussion
Pending.

## 14. Limitations
Uneven reporting; positional uncertainty; small sample; ~5 km rainfall cells; daily values disaggregated from pentads;
possible mismatch between local event date and the product's day; unrecorded floods in reference years.

## 15. Conclusion
Pending.

## 16. References
- Climate Hazards Center (2026). The Climate Hazards Center Infrared Precipitation with Stations, Version 3. *Scientific Data*, 13, 718. doi:10.1038/s41597-026-07096-4 *(complete author list to be added)*
- Johnson, R. M., et al. (2025). 'HiFlo-DAT': A flood hazard event-disaster database for the Kullu District, Himachal Pradesh, Indian Himalaya. *IJDRR*, 120, 105336. doi:10.1016/j.ijdrr.2025.105336
- Sharma, P., & Sharma, S. (2026). Flood risk follows valleys, not grids. Preprint, arXiv:2603.15681.

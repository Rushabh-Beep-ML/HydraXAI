# Research integrity report (29 December 2026)

## Findings
- The paper (.docx) on `main` reports unsupported metrics and a Western Ghats study area. Archived on this branch.
- Three figures derive from random or synthetic data. Archived on this branch.
- `research/literature_review_matrix.csv`: the first paper title did not turn up in one web search; the other two were not
  checked. Treat all three rows as unverified until the author locates each paper.
- No CHIRPS script, results, inventory, boundary or DEM files are in the repository's history.
- LightGBM `subsample` had no effect without `subsample_freq`; fixed.

## Not done
Real CHIRPS extraction, DEM QA, event analysis, modelling, SHAP.

## Claims supported
Software mechanics pass tests on synthetic fixtures. Nothing empirical.

## Check outside this branch
The Zenodo record (10.5281/zenodo.22982296) may include the unsupported paper; its files were not checked.

## Phase 2 (29 December 2026)
- Added: file inventory, anomaly analysis, DEM terrain QA, single pipeline command; antecedent window changed 14 to 15 days.
- Literature matrix replaced; the three earlier titles did not turn up in searches.
- Not run on real data: no local datasets available in the working environment and data hosts unreachable.
- Not compared: the author's `run_hydraxai_chirps_extraction.py` (not available).
- Open: confirm the 24 events fall inside Kullu/Manali subdistricts; confirm CHIRPS licence (CHC states a public-domain
  waiver, project notes say CC-BY-4.0); DEM flow conditioning not implemented; event/terrain comparison tables not implemented.

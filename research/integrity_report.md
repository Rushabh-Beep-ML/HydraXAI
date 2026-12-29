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

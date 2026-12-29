# Label and model feasibility (Kullu–Manali)

Based on inventory figures recorded by the author; the inventory file has not been inspected in this repository.

## Position
Supervised flood/no-flood classification is not currently defensible.
- 24 exact-date events (2000–2020), fewer independent once shared storms and repeated coordinates are grouped.
- No observed negatives; reporting is incomplete.
- Positional uncertainty varies, so point terrain values may describe the wrong slope or channel.
- CHIRPS cells (0.05 degrees) are about 5 km across, so nearby events share rainfall values.

## Options
| Approach | Strength | Weakness |
|---|---|---|
| Event rainfall vs. same location and calendar window in other years (recommended) | Needs no spatial negatives; controls for fixed terrain | Needs extra CHIRPS years; comparison years may hold unrecorded floods; association only |
| Positive-unlabelled learning | Does not call unlabelled cells negative | Assumes positives are sampled representatively, which reporting bias undermines; too few events |
| Pseudo-absence classification | Familiar workflow | Scores depend heavily on the sampling choice |
| Terrain description of event sites | Simple, transparent | Descriptive only |

## Before analysis
Fix the event filter (process type, date precision, positional category), the event-clustering rule, rainfall windows,
comparison years and test statistic **before** looking at rainfall results.

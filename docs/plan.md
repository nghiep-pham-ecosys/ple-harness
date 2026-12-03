# Plan

Target: reach the top 100 of Stage 1 (writeup score) by 2027-01-05 23:59 UTC.

| Step | Done when |
|---|---|
| 1. Baseline | The copied harness passes `kit check` and runs 5 dev tasks end to end |
| 2. Full dev run | `eval/run.py` exports `artifacts/` for all 29 dev tasks; score in `manifest.json` |
| 3. Error analysis | Every failed dev task has a cause in `docs/experiments.md` |
| 4. Improvements | Each change is one PR with a before/after dev score and cost |
| 5. Second model | The same harness runs on a second `google-cloud/<id>` model for the comparison |
| 6. Writeup | Draft ≤ 2,000 words with 3 figures (architecture, score vs cost, error analysis) |

Model access is the open question: a google-cloud model needs a proxy that serves that exact model.
Options and costs are in `docs/experiments.md` before any paid run.

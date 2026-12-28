# Plan

Target: reach the top 100 of Stage 1 (writeup score) by 2027-01-05 23:59 UTC.

This is the plan of 2026-12-03. Outcome: the writeup was submitted on 2026-12-06. Step 2 stopped at 24 of 29 tasks and
step 5 was not run; see the status section of `README.md`.

| Step | Done when |
|---|---|
| 1. Baseline | The copied harness passes `kit check` and runs 5 dev tasks end to end |
| 2. Full dev run | `eval/run.py` exports `artifacts/` for all 29 dev tasks; score in `manifest.json` |
| 3. Error analysis | Every failed dev task has a cause in `docs/experiments.md` |
| 4. Improvements | Each change is one PR with a before/after dev score and cost |
| 5. Second model | The same harness runs on a second `google-cloud/<id>` model for the comparison |
| 6. Writeup | Draft ≤ 2,000 words with 3 figures (architecture, score vs cost, error analysis) |

Model access: the dev runs called `google-cloud/gemini-3.8-flash` through the kit's model proxy (`docs/experiments.md`).

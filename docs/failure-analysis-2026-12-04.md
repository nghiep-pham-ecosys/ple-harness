# Failure analysis: dev runs 2 and 3 (2026-12-04)

Source: the runs saved under `runs/vm-2026-12-04/` (gitignored): `results.json`, each trial's `verifier/`,
`agent/trajectory.json` and `deliverables/`. Model `google-cloud/gemini-3.8-flash`, judge `gemini-3.8-flash`.
Run 2: 29 tasks, harness 0211ffa. Run 3: 8 tasks, harness c855987 with `TOKEN_BUDGET` 8 M.

## Where the points went

| Class | Tasks | Score | What the logs show |
|---|---|---|---|
| A. Spend cap hit (infra) | run 2: 10 (8 within 4-19 s, data-hall-device-takeoff after 67 M tokens, heat-rejection-life-cycle-cost after 22.6 M) | 0 | 403 "Spend cap breached" from the proxy; `ERR_NO_SUBMISSION`. 3 of them are the rubric tasks (pre-application-capacity-response, permission-to-operate-memo, backfeed-energization-reply): the regrade had no deliverables to grade, so they still need a real run. |
| B. Token budget reached, nothing written | run 3: wind-diaphragm-shear, seismic-diaphragm-shear, roof-deck-design, cooling-water-flush-plan, lv-cable-sizing | 0 | 136-168 tool calls, 8.2-8.3 M tokens each, `ERR_NO_SUBMISSION`: no `output/submission.zip`. 45-58 % of calls re-read PDFs and spreadsheets (pdfplumber/openpyxl in `python -c`), often the same files again after a context compaction. cooling-water-flush-plan's final message still claims 16 checks passed. |
| C. Submitted, hard gates failed | data-hall-mep-routing (68 M tokens, 1,107 calls), data-hall-mep-routing-offset (60 M) | 0 | Connectivity gate failed: cable tray and busway "not fed" from the service entry (and a clash in the offset task). The final message ticks every requirement as met. 88 % of calls were Python routing attempts; the first output file came at call 473. |
| D. Submitted, partial credit, hard constraints missed | foundation-strategy 0.275, eor-review-corrections 0.142, division-26-specifications 0.192, mv-conveyance-study 0.201 | 0.14-0.28 | `hard_pass_rate` 0 in all four; register recall 0.18-0.86, precision 0.91-1.0. The agent finds most items but does not meet the hard rules the grader gates on. |
| E. Normal partial or full credit | data-center-site-model 1.0, fire-test-validation-memo 0.596, landscape-sheet-revision 0.571, solar-witness-test-package 0.373, frame-extension-method 0.358, engineers-estimate-check 0.348, fire-solve-convergence 0.326, footing-settlement-verification 0.306, emergency-spillway-check 0.297, shoring-design-verification 0.230, solar-supplemental-review 0.221, les-mesh-resolution 0.122, fill-compaction-acceptance 0.111 | 0.11-1.0 | 2.6-8.7 M tokens, 49-143 calls. |

Tokens and score: every task above 13 M input tokens scored 0.28 or less, and all four above 22 M scored 0.
More tokens meant the agent was lost, not closer.

## Fixes, in order of expected gain per cost

1. **Write the deliverable early and keep it valid** (class B, 5 tasks at 0). After reading the task, create the
   required output (for example `output/submission.zip` from the template) with placeholders, then update it as
   results come in. Warn the model at 50 % and 80 % of `TOKEN_BUDGET`; at the limit, the last step packages
   what exists instead of writing a summary. A partial submission scores; no submission scores 0.
2. **Read each document once** (class B). Convert every PDF and sheet to text under a work folder at the start
   and keep a `notes.md` of facts and decisions; the compaction summary names both files, so the agent does not
   re-read the sources after compaction.
3. **Check the acceptance criteria before finishing** (classes C and D). Extract the task's hard requirements into
   a checklist at the start, compute each check with code against the produced files before the final message,
   and never tick a requirement in the final message that no check computed. MEP routing would have seen
   "network not fed" from its own connectivity check.
4. **Budget by task kind** instead of one number: 8 M stops multi-step calculation tasks before they write
   anything, while 60 M was waste. Start with 12-15 M for calculation tasks, a no-progress stop (no write to the
   work folder in 20 calls), and measure again.
5. **Run the 3 rubric tasks for real** (class A): they have never produced a deliverable.
6. **Final run on the final harness**: run-2 artifacts come from an older harness version; the submission needs
   all 29 tasks from one version. Run 2 cost about 5.0 M VND of Vertex usage for 385 M input tokens (caching
   included), so a full run needs about 2.5-3 M VND of credit with the budget above.

## For the writeup

- Cost control as a harness feature: per-task token budget, monthly spend cap, and the lesson that a 403 from the
  model looked like a harness crash.
- Failure classes with numbers: the token-versus-score pattern, the "claims passed, gate failed" MEP case.
- The score path: run 2 0.173 → run 2 + run 3 ~0.196 → after fixes 1-4.

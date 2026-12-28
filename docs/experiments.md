# Experiments

One entry per dev run: date, commit, model, tasks, score, cost, notes.

## 2026-12-03 baseline setup

- Runner: GCE VM e2-standard-8 (8 vCPU, 32 GB, 300 GB pd-balanced), us-central1-a, Docker + Harbor 0.20.0.
- Model: `google-cloud/gemini-3.8-flash` through `kit/model_proxy` (Vertex AI, the VM's service account).
- Judge: `JUDGE_MODEL=gemini-3.8-flash` (not the leaderboard's Claude Opus 5.5 judge; organizers re-score).
- `kit check`: build, model, listen, smoke and mcp stages pass with the unchanged reference harness.
- Run 1: 3 structural `checks` tasks, one at a time, harness 65d48a5 with `model_api` set on the VM (equivalent to 0211ffa without the stderr log).

| Task | Score | Runtime | Input tokens (cached) | Output tokens |
|---|---|---|---|---|
| wind-diaphragm-shear | 0.146 | 3,225 s | 10,834,659 (8,857,701) | 385,519 |
| seismic-diaphragm-shear | 0.240 | 3,644 s | 15,936,219 (12,244,476) | 349,787 |
| roof-deck-design | 0.240 | 3,833 s | 15,525,597 (12,466,963) | 391,489 |
| **Mean** | **0.209** | | | |

  About 80 % of input tokens were cache reads. Cost per task: pending the billing export (Vertex AI usage shows up within about 24 h).
- Run 2: all 29 dev tasks on e2-standard-16 (2 slots), harness 0211ffa. Started 2026-12-03 ~15:00 +07; the first
  download of 26 tasks hit Hugging Face rate limits (HTTP 429). Result: 16 of 29 tasks measured, mean of 29 0.173,
  341.5 M input tokens; the Vertex AI spend cap (403) cut the run.
- Run 3 (2026-12-04): the 8 tasks that hit the cap, harness c855987 with `TOKEN_BUDGET` 8 M. Result: all 8 measured,
  mean 0.080, 53.0 M input tokens; 5 tasks reached the budget and scored 0.
- Per-task results and causes of runs 2 and 3: `docs/failure-analysis-2026-12-04.md`.

## 2026-12-04 final run 1 (final1)

- Runner: GCE VM e2-custom-12-49152 (12 vCPU, 48 GB), 400 GB pd-standard; 2 trials at a time.
- Harness `49acfee`, `TOKEN_BUDGET` 14,000,000, `COMPACT_AT_TOKENS` 90,000; model and judge `gemini-3.8-flash`.
- `kit check` passed at 13:10:32 UTC on 04/12. Task image builds ran until the first trial at 21:24:15 UTC (8 h 14 min).
  5 images did not build within 3,600 s and their tasks were not run: engineers-estimate-check,
  footing-settlement-verification, solar-supplemental-review, solar-witness-test-package,
  pre-application-capacity-response. 24 tasks were queued.
- 19 trials finished by 03:03:56 UTC on 05/12 (data: `runs/final1-partial-0905/`, gitignored):

| Measure | Value |
|---|---|
| Mean score (19 tasks) | 0.275 (run 2 on the same 19 tasks: 0.199) |
| Input tokens | 222.4 M, of which 168.1 M cached (75.6 %) |
| Output tokens | 3.77 M |
| Model calls counted toward the budget | 2,307, 180.2 M input tokens |
| Compaction notes calls (not counted) | 42.2 M input tokens |
| Trials above 14 M input in total | 10 of 19 (largest 18.43 M) |
| Agent time | 10.38 h in all, 8.4-72.1 min per trial |
| Zero scores | cooling-water-flush-plan, data-hall-device-takeoff, data-hall-mep-routing, data-hall-mep-routing-offset |

- Final result, all 24 queued tasks: 6.343 points, mean of 29 0.219 (0.264 of 24), 261.1 M input tokens
  (`docs/writeup/draft.md` §1; rewards in `artifacts/manifest.json` at tag `submission-final1`).
- Per-trial numbers, causes and the next-run design: `docs/design-2026-12-05.md`.
- Cost: the billed Vertex figure was not recorded here; the design doc §2.3 has an estimate for the first 19 trials.

## 2026-12-05 harness changes for dev run B (ple-harness#9)

Design: `docs/design-2026-12-05.md` §4. Unit tests only (fake endpoint); no model call, no cloud run.

- H1: every model call counts toward `TOKEN_BUDGET`, compaction notes calls included; each prints a `serve.log` line
  `model call: N in / C cached / M out tokens (call|notes K, used U of B)`.
- H2: compaction cuts the prompt to `COMPACT_TARGET_TOKENS` (60,000) in one pass: reasoning text only on the newest
  assistant turn (signature fields kept), old results and old tool-call arguments over 600 characters cut, then the
  oldest turns dropped for `notes.md` + `checklist.md`; one notes call only when `notes.md` is empty, never repeated
  after a failure; a `context: compacted` line gives the prompt size per field.
- H3: after each compaction and every 25 calls the harness shows the first 3,000 characters of `/tmp/work/notes.md`
  and asks for an update (or asks to write it); the cut marker points to `notes.md` instead of "run the tool again".
- H4: package checkpoints at 30, 50 and 80 % of budget or time: when a deliverable the task names is missing or was
  not written in the last 25 calls (or, with none named, `/tmp/work/package.py` is missing), a note asks to run the
  one re-runnable `/tmp/work/package.py` that the system prompt now asks for.
- H5: after 20 model calls with no file written under `/tmp/work/` or a deliverable's folder (by `write_file`,
  `edit_file` or a command, found by modification time), a note asks to record what blocks the work in `notes.md`,
  run `package.py` and change approach.
- H6: `TOKEN_BUDGET` 10,000,000 in `submission.yaml` (was 14,000,000), every call counted (H1); budget notes at 50 and
  80 % (was 85 %).
- H8 (ple-harness#10): `VIEW_IMAGE=1` (set in `submission.yaml`; off by default in `serve.py`) adds a `view_image`
  tool: a PNG or JPEG goes to the model as an `image_url` part of a user message after the tool results, downscaled
  in the task container to 1,568 px on its longest side (`VIEW_IMAGE_MAX_SIDE`; python3 + Pillow, else ImageMagick,
  else the original within 3 MB), in view for 10 model calls and 3 images at most; image tokens count toward
  `TOKEN_BUDGET` through the reported usage (or a 258-tokens-per-768-px-tile estimate without usage), and a 400 that
  refuses images removes them and turns the tool off. The kit proxy (LiteLLM 1.90.0, `vertex_ai/gemini-*`) passes
  data-URL image parts to Vertex as `inline_data` (read from the LiteLLM source, not run).
- I2 (ple-harness#12): `READ_DOC=1` (set in `submission.yaml`; off by default in `serve.py`) adds a `read_doc` tool:
  the first call converts a PDF (pdftotext, else pypdf, PyMuPDF or pdfminer.six), xlsx (openpyxl cached values,
  else the standard library), docx (standard library), csv or text file in the task container to
  `/tmp/work/docs/<name>.<hash>.txt` with a marker line per PDF page or sheet; it returns the pages or lines asked
  for, 20,000 characters at most with where to go on; a repeat call reads the cache (converted again only when the
  source is newer), says so, and names the model call that was shown the same lines; the cache does not count as
  progress for H5.
- I3 (ple-harness#13): `DELIVERABLE_CHECK` (on by default; `"1"` in `submission.yaml`): when the model first answers
  without a tool call, the harness checks each deliverable the task names (H4) or `/tmp/work/checklist.md` names (in
  an output-like folder, or under a deliverable heading or word and new since the start): it exists, opens as its
  format (zip with members, xlsx, xlsm, docx, pptx, pdf, json, jsonl, csv, tsv; a header-only CSV counts as a
  problem) with stdlib python3 in the task container, and changed since the first version a probe saw (when that was
  25 or more calls ago; a template left as given counts). Problems go back to the model once as a user message; the
  next answer ends the run. Checklist deliverables also join the H4 checkpoints (30 at most in all).
- I4 (ple-harness#14): `PHASE_BUDGETS` (off by default in `serve.py`; set in `submission.yaml` with `TOKEN_BUDGET`)
  splits the budget into understand 10 %, checklist 5 %, draft 12 %, compute 43 %, verify 12 % and package 18 %;
  unspent share passes on, so a phase ends at 10, 15, 27, 70, 82 and 100 % of the counted budget. The phase moves
  forward from tool activity (writing checklist.md; writing a deliverable or package.py; then running code, a work
  file or a task tool; then reading checklist.md or a check script; then package.py or a zip) and, before an early
  phase is called spent, from one probe for checklist.md, package.py and new deliverables. When the phase's end
  passes, one note names the phase the budget reached and what to do there (5 notes at most per task); a turn that
  already got an H4, H5 or H6 note holds the phase note back to the next turn. A `phase:` line in `serve.log` marks
  each change with the call and tokens used, so a dev run gives tokens per phase.
- I5 (ple-harness#15): `REVIEW_PASS` (off by default in `serve.py`; `"0"` in `submission.yaml`): at the first answer
  without a tool call, after the I3 deliverable check, one model call without tools sees only `checklist.md`, the
  file list with sizes and the last check output (the agent's last check command or check tool, and I3's findings)
  and names the unmet checklist items. Its note and I3's go back in one message, once, so the two add one round at
  most; with the switch on that round has 10 model calls, then the summary call. The reviewer call counts toward
  `TOKEN_BUDGET` (`review` in `serve.log`): at most 3 parts of 5,000 characters plus its prompt (about 4,500 tokens
  in) and 8,000 tokens out; it is skipped without a checklist or when the budget or time cannot pay for it and a turn.

## 2026-12-05 dev run B1 (option B, first arm)

- Harness `eed6740` (H1-H6, H8 view_image, I2 read_doc, I3 deliverable check, I4 phase budgets; I5 off), effort high,
  `TOKEN_BUDGET` 10 M, `--no-export`, 5 design tasks, 2 at a time, new GCP account, final1 disk (images reused).
  kit check: all stages pass (mcp stage 55,434 input tokens against 22,972 on `49acfee`). Run 05:05-06:19 UTC.

| Task | B1 score | B1 input M (cached %) | calls | max prompt k | final1 score | final1 input M | final1 max k |
|---|---|---|---|---|---|---|---|
| cooling-water-flush-plan | 0.192 | 8.2 (87) | 160 | 112 | 0.000 | 9.5 | 154 |
| data-hall-device-takeoff | 0.000 (valid 1) | 10.2 (67) | 201 | 100 | 0.000 (valid 0, NO_TAKEOFF) | 16.3 | 147 |
| fire-solve-convergence | 0.310 | 4.8 (53) | 95 | 92 | 0.295 | 5.2 | 111 |
| landscape-sheet-revision | 0.390 | 2.5 (82) | 45 | 92 | 0.922 | 3.3 | 99 |
| wind-diaphragm-shear | 0.122 | 8.8 (87) | 176 | 92 | 0.175 | 12.9 | 181 |
| **Total** | **1.014** | **34.5** | | | **1.391** | **47.1** | |

- Mechanics: input tokens -27 % on the same tasks; the counted budget held (device-takeoff stopped at 10.2 M);
  max prompt 92-112 k against 99-181 k; both packaging failures of final1 now grade a valid deliverable
  (cooling-water scores for the first time in 4 runs). view_image used in 4 tasks (47 calls in device-takeoff),
  read_doc in 4, I3 found 0 problems in 4 tasks.
- Score: points per M input tokens equal (0.0294 vs 0.0295). landscape-sheet-revision fell 0.922 → 0.390 on the
  judge-graded rubric; it moved 0.571 → 0.922 between run 2 and final1, so single-run noise is the first suspect.
- Cost: about 0.45 M VND at 13,000 VND per M *(verify on the Console after ~24 h)*.

## 2026-12-05 dev run B2 (option B, effort medium)

- As B1 with `REASONING_EFFORT` medium (set in the VM copy of `submission.yaml`). Run 06:43-07:36 UTC.

| Task | B2 score | B2 input M | B2 calls | max prompt k | B1 score | B1 input M |
|---|---|---|---|---|---|---|
| cooling-water-flush-plan | 0.169 | 3.5 | 82 | 93 | 0.192 | 8.2 |
| data-hall-device-takeoff | 0.174 | 8.7 | 175 | 91 | 0.000 | 10.2 |
| fire-solve-convergence | 0.380 | 2.2 | 50 | 93 | 0.310 | 4.8 |
| landscape-sheet-revision | 0.805 | 3.7 | 73 | 103 | 0.390 | 2.5 |
| wind-diaphragm-shear | 0.098 | 8.8 | 181 | 94 | 0.122 | 8.8 |
| **Total** | **1.627** | **26.9** | | | **1.014** | **34.5** |

- Points per M input tokens 0.0605 (B2) against 0.0294 (B1) and 0.0295 (final1, same tasks); output tokens 481 k
  against 621 k. landscape back to 0.805 (the B1 drop was judge noise); device-takeoff scores for the first time.
- Decision: run C uses effort medium (committed in `submission.yaml`).

## 2026-12-05 run C (split across two accounts; results fetched 2026-12-06)

- Harness `f46cc74` (the B2 settings: effort medium, `TOKEN_BUDGET` 10 M, H1-H6, H8, I2-I4 on, I5 off), unchanged on
  both VMs (manifest `dirty: false`), export on, judge `gemini-3.8-flash`, dataset revision `9ca4de8` (as final1).
- Part `c-part-new` (new account, 15 tasks, final1 disk): 09:08-12:26 UTC, exit 0, all 15 measured.
- Part `c-part-old3` (old account, 13 tasks, 250 GB pd-balanced): 12:19-15:21 UTC, exit 1. The VM disk filled
  (`OSError: [Errno 28] No space left on device` in all three attempts' `harbor.log`), so only
  footing-settlement-verification was measured. engineers-estimate-check and pre-application-capacity-response died
  in the evaluator (CancelledError, OSError); the other 10 tasks never got a trial. engineers-estimate-check was
  running every time the disk filled; that it is the cause is *unverified*. `c-part-old` and `c-part-old2` are void
  (an image that did not build, then a full disk).
- solar-supplemental-review was not run: its image did not build on the old VM (failed install step, 1,041 s).
- `artifacts/` now holds 16 of 29 tasks, imported with `kit artifacts --from` from the two runs; 13 tasks count 0.

| Task | C score | C input M (cached %) | C output k | C time s | final1 score | final1 input M |
|---|---|---|---|---|---|---|
| data-hall-mep-routing-offset | 0.000 | 9.1 (87) | 114 | 2904 | 0.000 | 18.4 |
| seismic-diaphragm-shear | 0.205 | 8.0 (90) | 168 | 1463 | 0.255 | 17.2 |
| foundation-strategy | 0.237 | 7.9 (90) | 119 | 1682 | 0.275 | 17.0 |
| division-26-specifications | 0.088 | 10.1 (91) | 132 | 1828 | 0.152 | 16.4 |
| data-hall-device-takeoff | 0.000 | 10.1 (89) | 65 | 2843 | 0.000 | 16.3 |
| eor-review-corrections | 0.000 | 10.1 (90) | 105 | 1329 | 0.218 | 16.1 |
| data-hall-mep-routing | 0.607 | 8.2 (85) | 158 | 1953 | 0.000 | 16.0 |
| mv-conveyance-study | 0.114 | 8.6 (89) | 99 | 1413 | 0.199 | 15.9 |
| heat-rejection-life-cycle-cost | 0.157 | 9.1 (91) | 74 | 959 | 0.271 | 15.7 |
| roof-deck-design | 0.200 | 6.2 (89) | 123 | 1163 | 0.186 | 14.7 |
| cooling-water-flush-plan | 0.142 | 5.9 (87) | 148 | 1537 | 0.000 | 9.5 |
| fire-solve-convergence | 0.302 | 2.0 (84) | 48 | 469 | 0.295 | 5.2 |
| landscape-sheet-revision | 0.234 | 1.7 (84) | 55 | 542 | 0.922 | 3.3 |
| lv-cable-sizing | 0.256 | 6.0 (90) | 131 | 1062 | 0.282 | 14.8 |
| wind-diaphragm-shear | 0.089 | 4.0 (89) | 133 | 1033 | 0.175 | 12.9 |
| footing-settlement-verification | 0.468 | 5.3 (87) | 98 | 1187 | not run (image) | - |
| **16 measured tasks** | **3.100** | **112.3 (89)** | **1,768** | | **3.229** | **209.3** |

- 29-task dev mean: C so far 3.100 / 29 = **0.107** (13 tasks at 0); final1 0.219 (6.343 / 29).
- On the 15 tasks both runs measured (final1 did not run footing-settlement-verification): C 2.632 against final1
  3.229 (-18 %) with 51 % of the input tokens (107.0 M against 209.3 M); points per M input 0.0246 against 0.0154.
- Gains: data-hall-mep-routing (0 → 0.607), cooling-water-flush-plan (0 → 0.142), footing-settlement-verification
  (first score). Losses: eor-review-corrections (0.218 → 0), landscape-sheet-revision (0.922 → 0.234, the judge-graded
  task that moved 0.39-0.92 across B1, B2 and final1), heat-rejection, mv-conveyance and division-26 (-0.06 to -0.11).
- The 13 tasks C has not measured scored 3.115 in final1 (data-center-site-model 1.0 of it). Their artifacts are
  not in `artifacts/`: final1 came from harness `49acfee`, and an entry's artifacts must come from the committed
  harness.
- Tokens recorded: 107.0 M input (95.0 M cached) and 1.67 M output in `c-part-new`; 13.2 M input and 0.27 M output in
  the `c-part-old3` trials that wrote a result. The three engineers-estimate-check trials and the first
  footing-settlement-verification trial wrote no token count, so the old account spent more than recorded
  *(verify on the Console)*.
- Cost: at 13,000 VND per M input *(verify)*, `c-part-new` ≈ 1.39 M VND and the recorded part of `c-part-old3`
  ≈ 0.17 M VND, plus VM time. Real spend: Console only (Billing → Reports), since neither project has the Cloud
  Billing API enabled or a billing export.

### Cost estimates for what is left (not run)

Rates as above: 13,000 VND per M input for Gemini 3.8 Flash (blended), VM ~10,500 VND/h *(verify)*. C used 7.0 M
input per task on average (16 tasks).

| Run | Tasks | Model cost (VND) | VM (VND) | Notes |
|---|---|---|---|---|
| Rest of C | the 12 old-account tasks with no measurement | 12 × 5-10 M ≈ 0.8-1.6 M (expected ~1.1 M at 7 M per task) | 4-6 h ≈ 40,000-65,000 | needs a VM disk with room first: the old VM filled 250 GB |
| solar-supplemental-review | 1 | 5-10 M ≈ 65,000-130,000 | image build up to 3 h + 0.5 h run ≈ 37,000 | its image build failed once at an install step |
| gpt-oss pilot | 3 | at ~$0.15/M input, ~$0.60/M output *(verify)*, no cache discount: ≈ 60,000-140,000 | ≈ 40,000 | runbook gate |
| gpt-oss full | 29 | ≈ 0.6-1.3 M | ≈ 100,000-150,000 | after the pilot passes |

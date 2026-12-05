# Competition fit review and the run-more-or-write decision (2026-12-05)

Status: review for Nghiep. No cloud run, no model call and no harness change were made for this document.
Inputs: the public competition pages and the `google-research/ple` repository at commit
`5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2` (sources in §8), this repo's docs, issues #9-#15, and the saved runs
(`runs/final1-partial-0905/`, 19 trials; `runs/vm-2026-12-04/`, runs 2 and 3). `final1-full` was not on disk yet.

Labels: *(verify)* = a price, rate or limit not checked today; *unverified* = a claim or inference this document
could not confirm from a primary source. Quotes are as returned by the fetch tool on 2026-12-05.

## 0. Verified on the official Kaggle Overview (orchestrator, 2026-12-05 11:15 ICT, logged-in Chrome)

Source: https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview (Overview tab, read in full).
Every *unverified (secondary)* row in §2.2 and the rubric in §2.3 match the official page, with these additions:

- Rubric confirmed: Insight & Failure Analysis 25, Engineering Reasoning 25, Cross-Model Generalizability 15,
  Efficiency & Scaling 20, Clarity & Visuals 15. Stage 1 is a qualification gate; the top 100 go to Stage 2.
- Required: ≤ 2,000 words, a Media Gallery cover image, 3 figures (architecture, score vs cost, failure breakdown on
  the 29 dev tasks), the repo URL and the 40-character commit SHA at the top. The commit holds `submission.yaml`,
  `serve.py`/`harness.py`, an Apache-2.0 or MIT licence and the unpacked `artifacts/` from `eval/run.py`, and passes
  `kit check` and `kit artifacts`. A private repo needs the `ple-submission` GitHub App and must go public at close.
- Cross-model: "at least two models (including any local open-weight or personal API models)": the second model does
  not have to be a paid google-cloud model.
- Stage 2 re-runs a random dev sample live; committed artifacts must reproduce, so they must come from the submitted
  harness version.
- Stage 2: 56 hidden tasks, 3 runs each, 2 CPUs / 4 GB RAM, 6 h per task, judge Claude Opus 5.5; prizes go to the
  top 3 by mean score on the score-cost Pareto frontier, with a mean of at least 0.138. HTTP 400 errors and agent
  crashes count against the score.
- 11 sponsored models now, including Gemini 4 Carbon, Neon, Hydrogen and Argon (added after launch).
- Deadline 2027-01-05 23:59 UTC (= 2027-01-06 06:59 ICT). Submitting needs Kaggle identity verification (the
  page shows "Verify now" on this account).

## 1. Summary

1. Vòng 1 (Stage 1) chấm **bài Writeup**, không chấm điểm dev: ≤ 2,000 từ, 3 hình bắt buộc, thang 100 điểm; top 100 vào
   vòng 2 (56 bài ẩn, 3 lần chạy, xếp theo điểm và chi phí). Nguồn chính thức (Kaggle) cần đăng nhập/JS nên chưa đọc
   được; các con số này lấy từ nguồn thứ cấp trích luật Kaggle (*unverified*), và khớp với `docs/plan.md`.
2. Rubric 5 tiêu chí (thứ cấp): phân tích lỗi 25, lập luận kỹ thuật 25, **so sánh ≥ 2 model 15**, hiệu quả/chi phí 20,
   trình bày + hình 15. Ta đã có dữ liệu tốt cho phân tích lỗi và chi phí; **thiếu hẳn** model thứ hai, ablation có
   kiểm soát và 3 hình.
3. Chạy thêm chỉ đáng khi nó lấp một tiêu chí: B (5 bài, harness mới) + C (đủ 29 bài, một phiên bản harness để nộp
   artifacts) + model thứ hai rẻ (gpt-oss-120b). Không cần chạy lặp nhiều lần để "đuổi điểm" cho vòng 1.
4. Tiền: trần B 1 M VND đủ cho B1 (effort high) + một nhánh I1 (medium) ở mức kỳ vọng, **không đủ** cho nhánh low hay
   lặp riêng (I6). Sau final1, credit tài khoản mới và trần Vertex tháng 12 (₫6 M) có thể **không đủ cho B + C + model
   thứ hai** (*verify* trên Console).
5. Đề xuất: viết ngay từ hôm nay (khung + hình 1 và 3 từ dữ liệu có), chạy theo phương án L ở §6, dừng mọi lượt chạy
   trước 2026-12-20, nộp Writeup trước 2027-01-03.

## 2. How the competition is judged

### 2.1 What could and could not be read

| Source | Read? | Note |
|---|---|---|
| Kaggle competition page, overview, rules, writeups, leaderboard tabs | No | Every tab returns HTTP 200 with a JavaScript shell and no text; the content needs a browser session. Not guessed. |
| ple-bench.com (home, competition, guide, leaderboard) | Yes | Official organizer site; it points to Kaggle for entries. |
| `google-research/ple` docs | Yes | Official kit. Written before submission details were final: `docs/rules.md` says they "will be announced". |
| Secondary pages that cite the Kaggle rules | Yes | A listing (checked against Kaggle on 2026-12-04, by its own note), a deadline blog, a news post, and a competitor's public rules notes (from Kaggle, 2026-11-25, by its own note). Used only where no primary page was readable, and labelled. |

Working rule: where the Kaggle rules and the kit docs differ, the Kaggle rules apply. The kit itself defers to the
competition site: `docs/rules.md` says "Submission details, including dates, will be announced".

### 2.2 Facts, with sources

| Topic | Fact | Source (short quote) | Status |
|---|---|---|---|
| Dates | 2026-11-09 to 2027-01-05 | ple-bench.com: "November 9, 2026 – January 5, 2027" | official |
| Deadline time | 23:59 UTC on 2027-01-05 | deadline blog: "11:59 PM UTC, = 05:29 IST on 6 Jan" | *unverified* (secondary) |
| Where to enter | Kaggle Writeups | guide: "Entries are submitted on Kaggle." | official |
| Prizes | $250k / $100k / $50k | ple-bench.com: "1st 250K USD, 2nd 100K USD, 3rd 50K USD" | official |
| Stage 1 | A Kaggle Writeup, 100-point rubric | listing: "up to 2,000 words with three required figures, scored on a 100 point rubric" | *unverified* (secondary) |
| Stage 1 → 2 | Top 100 go on | listing: "the top 100 go to Stage 2"; news post: "top 100 qualifying entries advance" | *unverified* (secondary) |
| Rubric | 5 criteria, see §2.3 | competitor notes only | *unverified* (single secondary source) |
| Stage 2 runs | 3 runs on 56 hidden tasks | ple-bench.com: "Three runs per harness and model."; listing: "Three runs on the hidden tasks in a 2 CPU, 4 GB container" | official (runs) |
| Prize rule | Pareto frontier of score and cost, mean ≥ 0.138 | listing: "minimum mean score 0.138" | *unverified* (secondary) |
| Cost metric | Tokens at list price, cached reads included | leaderboard: "Cost per task is calculated from token usage at list prices, including cached reads." | official (benchmark leaderboard) |
| Judge | Claude Opus 5.5 at its standard effort | leaderboard: "Claude Opus 5.5 grades the tasks that use a rubric."; `eval/README.md`: "other judge models only approximate" | official |
| What the judge reads | Deliverables and the final message | guide: "LLM rubric judge reviewing deliverables and your closing summary" | official |
| Limits | 6 h per task, no internet, serve container 2 CPU / 4 GB | ple-bench.com: "6 hours per task", "No internet access"; guide: "2 CPUs, 4 GB RAM, read-only `/opt/harness`" | official |
| Scoring | Task score 0-1; design tasks gated | `docs/rules.md`: "breaking any hard constraint caps the item score at `0.4`"; "any task without a result in that run scores `0`" | official |
| Models | `model_api` must be a sponsored `google-cloud/<id>` model | guide: "Entries run on Google sponsored models only"; `docs/models.md`: other models "get `403`" | official; the count differs (8 on the guide page, 11 in `docs/models.md`); `gemini-3.8-flash` and `gpt-oss-120b` are on both |
| Artifacts | Exported by `eval/run.py` from the submitted harness and model | `docs/rules.md`: "Re-running individual dev tasks and exporting their results is fine"; no files made "with another model" | official |
| Mixed versions | Artifacts from an older harness version only warn | `docs/artifacts.md`: warns on "tasks from an earlier version of your harness" | official (warning, still graded; but see the rule above) |
| Reproduction | Organizers re-run sampled dev tasks | news post (summary): organizers "rerun the harness on sampled public tasks" | *unverified* (secondary) |
| Repo | Public at close, Apache 2.0 or MIT | listing: "Public GitHub repository under Apache 2.0 or MIT" | *unverified* (secondary) |
| Team | Up to 5, one submission per team | listing: "Teams of up to 5, one submission per team." | *unverified* (secondary) |
| Effort default | Highest level when the request omits it | `docs/models.md`: "`high` for Gemini and gpt-oss" | official |
| Harness vs model | The model matters most; the harness moves cost | Google Cloud blog: "Choice of model drives performance far more than the harness"; "harnesses significantly affect run cost" | official (organizer blog) |

Conflict to note: the competitor notes say that switching `model_api` after making artifacts with a local model does
not disqualify. `docs/rules.md` says artifacts must come from the declared model. We follow `docs/rules.md`; our
artifacts already use the declared model.

### 2.3 Stage 1 rubric (single secondary source, *unverified*)

| # | Criterion | Points | What it asks for |
|---|---|---|---|
| 1 | Insight and failure analysis | 25 | Non-obvious findings, real dev-set failures, controlled ablations ("add X, score A → B"), ideas that failed |
| 2 | Engineering reasoning | 25 | Walk through one dev task: the agent's trajectory against a licensed engineer's workflow |
| 3 | Cross-model generalizability | 15 | The 29 dev tasks with at least 2 models, ideally across families; which changes help all models; a comparison table |
| 4 | Efficiency and scaling | 20 | Dev score against compute budget (calls, tokens, runtime); mark the plateau; estimate headroom |
| 5 | Clarity and visuals | 15 | Written for ML researchers without an engineering background; key finding first; 3 figures; under 2,000 words |

Required figures (same source, and the same three as `docs/plan.md` step 6): (1) architecture diagram, (2) score
against cost, (3) dev-set failure breakdown. By the same source, the Stage 1 score is also the first tie-break in
Stage 2. Before the final outline, someone with a Kaggle session should read the Overview and Rules tabs and
confirm this table (question 8 in §7).

### 2.4 Where our numbers sit

- Benchmark leaderboard (hidden set, Claude Opus 5.5 judge, 3 runs): Gemini 3.8 Flash scores 0.174-0.282 at $2.39-3.61
  per task across 7 public harnesses; its native harness 0.275 at $2.60.
- Ours (dev set, Gemini 3.8 Flash judge, 1 run): final1 0.275 on 19 tasks, 11.7 M input tokens per task, about 152,000
  VND (about $5.8 at 26,000 VND/USD *(verify)*) per task at the blended 13,000 VND per M *(verify)*.
- So our harness spends roughly 1.6-2.5 times the cost per task of public harnesses on the same model. The comparison
  is *unverified*: dev and hidden tasks differ, and our VND rate is blended from the Console. It still matters,
  because the Stage 2 prize ranks on cost as well as score, and the organizer's blog says the harness mostly
  moves cost. The design target (H1-H6, 10 M budget, about 7.4 M per task) would be about 96,000 VND ($3.7) per task.

## 3. Gap table

| Criterion (weight) | What we have | What is missing | Cheapest way to close it | New spend (VND) |
|---|---|---|---|---|
| Gate: Writeup submitted | `docs/plan.md` outline | The text, and a submitted (not draft) Kaggle Writeup | Write from now; Nghiep submits on Kaggle | 0 |
| Gate: entry commit | Repo with `submission.yaml`, `serve.py`, Apache 2.0 `LICENSE`; `kit check` passed on 04/12 | No committed `artifacts/`; repo private; 40-character commit SHA in the Writeup | One full export from the harness we submit (C, or A2 for `49acfee`); private-to-public checklist before close | in C or A2 |
| Gate: one harness version for all 29 artifacts | final1 `49acfee`: 19 done, 5 running, 5 never built | 5 tasks without artifacts | C on the new harness, or A2 (the 5 unbuilt tasks on `49acfee`) | C 2.3-3.4 M or A2 ~0.85 M |
| 1. Insight and failure analysis (25) | `docs/failure-analysis-2026-12-04.md` (classes A-E), design §3 W1-W7 with token numbers; a failed idea with data (run 3: an 8 M budget left 5 tasks with no deliverable) | Controlled ablations with before/after numbers | B1 against final1 on the same 5 tasks (tokens, max prompt, packaging, re-reads); C against final1 on 29 tasks for score | in B and C |
| 2. Engineering reasoning (25) | Trajectories, verifier metrics, `final_message.md` for every final1 trial | One task walked through against an engineer's workflow | Write it from a final1 trajectory (for example seismic-diaphragm-shear or the MEP routing "claims met, gate failed" case) | 0 |
| 3. Cross-model (15) | Nothing: every run used Gemini 3.8 Flash | A second model on the 29 dev tasks and a table | `gpt-oss-120b` (another family; the default model of the copied `custom-openai` harness) on the final harness with `--no-export`: 3-task pilot, then 29. Needs H2 first: its window is 131,072 tokens and final1 prompts reached 228 k | ~0.1-0.4 M *(unverified, verify Vertex price)* |
| 4. Efficiency and scaling (20) | Tokens and scores for run 2 (no cap), run 3 (8 M cap), final1 (14 M cap); every task above 13 M input scored ≤ 0.28 in run 2 | Points from one harness version; a marked plateau; a headroom estimate | C at 10 M, B2 (effort medium), plus the older points labelled by version; leaderboard Flash costs as a reference line | in B and C |
| 5. Clarity and visuals (15) | None of the 3 figures | Architecture, score-against-cost, failure breakdown | Figures from the saved runs (matplotlib in scratch, image committed with the writeup) | 0 |
| Judge mismatch (all judged tasks) | 17 of 29 dev tasks are judge-graded (14 rubric, 3 checks-judge); ours used a Flash judge | Official-judge scores | State the judge in the Writeup; organizers re-score. Re-grading with Opus 5.5 is optional and may not be covered by credit *(verify)* | 0 (skip) |

## 4. Rules check of the design and of I1-I6

| Item | Allowed? | Rule touched | Note |
|---|---|---|---|
| H1 count every call, H6 10 M budget | Yes | none | Also lowers cost, which the Stage 2 prize counts |
| H2 compaction, H3 notes | Yes | none | Must keep the Gemini signature fields; no task-specific branch |
| H4 package checkpoint | Yes | Fair play: no task detection | Reads the deliverable path from the task text, never from `eval/dev_set.yaml` or a grader |
| H5 no-progress stop | Yes | none | Generic |
| H7 self-check, H8 `view_image` (#10) | Yes | Provider-hosted tools are refused | The image goes to the declared model as input; the tool runs inside the task container. Image tokens count toward the budget and toward the Stage 2 cost |
| I1 `REASONING_EFFORT` | Yes | none | The gateway default for Gemini is `high`. Risk: for Gemini 3 models the proxy relies on LiteLLM's mapping, and its own comment says LiteLLM "raises" `medium` to `high` for a model it does not know (`effort_default.py`). Check before paying for a medium arm (§5.3) |
| I2 `read_doc` (#12) | Yes | Fair play; no network | Converts project files inside the task container. The container has no network, so conversion must use libraries already in the task image and fall back when one is missing |
| I3 deliverable check (#13) | Yes | Fair play | Paths from the task text or the checklist only; never a grader or reference file |
| I4 phase budgets (#14) | Yes | none | Generic |
| I5 reviewer pass (#15) | Yes | `model_api` must match | The extra call must use the declared model: the evaluation key answers any other model with `403`. The judge reads the final message, so an honest list of unmet items is worth points on rubric tasks |
| I6 repeat runs | Yes, with care | "Re-running individual dev tasks ... is fine" | Our policy: export one complete run of the submitted harness; re-run a task only for an evaluator or infrastructure fault, never to keep the best of several runs. Reason: organizers re-run sampled dev tasks (*unverified*), and a best-of-N dev score would not reproduce |
| Ablation runs (B, cross-model) | Yes | Artifacts only from the submitted harness and model | Run with `--no-export`; only the final run writes `artifacts/` |
| `model_api` | Yes | `model_api` = model called | `google-cloud/gemini-3.8-flash` in `submission.yaml`; a second model is a local experiment only and never in the committed artifacts |
| Logs | Yes | "Do not log, store, publish, or share the prompts or files" (of test tasks) | Our logs stay in the evaluator's containers in Stage 2; the harness sends nothing elsewhere (egress allows only the model) |
| Test-set generalisation | Risk | none | Hidden set by discipline (README totals minus `eval/dev_set.yaml`): 6 structural, 9 civil, 18 electrical, 23 mechanical. Mechanical and electrical are 73 % of the hidden set against 55 % of dev, and they are our weakest dev areas (final1 means: 0.19 on 7 mechanical tasks, 0.12 on 3 electrical tasks). Fixes must stay generic (H7, I3, I5), never tuned to dev task names |

## 5. Evidence plan for the writeup

### 5.1 Noise (input to I6)

From run 2 (`0211ffa`) against final1 (`49acfee`), on the 13 tasks where both runs finished without the spend cap:
the 4 tasks that score 0 or 1 did not move; on the 9 mid-score tasks the mean absolute change was 0.072, the standard
deviation of the change 0.125, and the largest 0.351 (landscape-sheet-revision, a judge-graded task). The two runs
used different harness versions, so this is an upper bound on pure noise (*unverified*).

What it means for the protocol (rough estimate from those numbers):

- A 5-task comparison detects a mean change of about 0.11 or more (2 standard errors). So B can gate on mechanics (tokens, prompt size,
  packaging, re-reads), not on score.
- A 29-task comparison detects about 0.03-0.05. So a score claim ("v2 beats v1") needs C against final1 on all
  tasks, and if the change is smaller, the writeup claims cost, not score.

### 5.2 Figures and tables

| Item | Claim it supports | Runs needed | Have | New runs | Spend (VND) |
|---|---|---|---|---|---|
| Fig. 1 Architecture | Harness design (serve loop, budget, compaction, checks) | none | code | none | 0 |
| Fig. 2 Score against cost | Efficiency, plateau, headroom (criterion 4) | ≥ 3 budget or effort points; one harness version preferred | run 2, run 3, final1 (older versions) | C (10 M), B1/B2 points; leaderboard Flash costs as a labelled reference | in B and C |
| Fig. 3 Failure breakdown | Criterion 1 | 1 full run | final1 (19-24 tasks), run 2 | C updates it | in C |
| Table: mechanics ablation | "H1-H6 cut tokens by X % with the same output" | 1 run of the same 5 tasks per version | final1 for those 5 | B1 | ≤ 0.65 M |
| Table: score v1 against v2 | "v2 scores A → B" (only if Δ ≥ ~0.03-0.05) | 1 full run per version | final1 (24 of 29) | C | 2.3-3.4 M |
| Table: cross-model | Criterion 3 | 29 tasks on a second model | none | `gpt-oss-120b` on v2; v1 too if cheap | ~0.1-0.4 M per full run *(unverified)* |
| Table: effort | "medium costs X % less for about the same score" (tokens only) | 1 run of 5 tasks per level | none | B2 (medium) | ≤ 0.65 M |
| Error bars | Honest spread per task | 2 runs of the same tasks on one version | run 2 against final1 (confounded) | free if the harness does not change between B1 and C (the 5 B tasks run again inside C); else a 5-task repeat | 0 or ~0.48 M |
| Walkthrough | Criterion 2 | none | final1 trajectories | none | 0 |

### 5.3 Run protocol for option B (I1 and I6)

Rates: 13,000 VND per M input tokens, blended *(verify)*; worst case = 10 M budget × tasks.

| Step | Tasks | Settings | Gate before it | Expected tokens | Spend (VND) |
|---|---|---|---|---|---|
| B0 effort check | none | Read LiteLLM's Gemini level mapping for `gemini-3.8-flash` (no call); if unclear, one short call at `medium` and one at `high`, comparing reasoning tokens | #9 merged | ~0 | ~0 |
| B1 | the 5 design tasks | v2 (#9, #10, #12-#15 merged), `REASONING_EFFORT` high, `TOKEN_BUDGET` 10 M, `--no-export` | §8 checklist of the design doc | 25-40 M (max 50 M) | 0.33-0.52 M (max 0.65 M) |
| B2 (I1) | the same 5 | as B1 with `REASONING_EFFORT` medium | B0 shows `medium` reaches the model; B1 spent ≤ 0.5 M | 20-40 M (max 50 M) | 0.26-0.52 M (max 0.65 M) |
| Low arm | | `REASONING_EFFORT` low | | | not in the cap |
| I6 | | no dedicated repeat in B; the 5 tasks run again inside C | harness unchanged between B1 and C | | 0 |

- The 1 M VND cap covers B1 and B2 in the expected case (0.6-1.0 M with ~50,000 VM). It does **not** cover a low arm
  or a dedicated repeat: those need about 0.5-1.3 M more. The Vertex cap of 1 M stops B2 if B1 runs long, so B1
  always completes.
- Effort is judged on tokens and cost per task, never on the 5-task score (§5.1).
- C uses the effort level that wins on cost at equal mechanics, and runs all 29 tasks once with export.

## 6. Options with cost and time

Costs at 13,000 VND per M *(verify)*; VM about 10,500 VND per hour *(verify)*.

| Option | What | New spend (VND) | Rubric coverage | Done by |
|---|---|---|---|---|
| A. Write only | Let final1 finish; submit `49acfee` with its 24 artifacts (5 tasks score 0) | 0 | No cross-model (0 of 15), weak ablation | writeup 5-7 days |
| A2. Write + complete v1 | A plus the 5 unbuilt tasks on `49acfee` (all 29 from one version) | ~0.85 M | Same gaps as A | +1 day |
| **L. Lean evidence (recommended)** | B1 + B2 (§5.3), then C (29 tasks, v2, export), then `gpt-oss-120b` on v2 (3-task pilot, then 29, `--no-export`); I6 from the B1/C overlap | expected 3.0-4.8 M (B 0.6-1.0, C 2.3-3.4, second model 0.1-0.4); worst ~5.4 M (both caps reached) | All 5 criteria with data | runs by 2026-12-18, writeup in parallel |
| F. Full evidence | L plus a low arm, a second full C run for 2-run error bars, and a 5-task Gemini 4 Hydrogen point | ~8-9 M | Strongest | over the credit; not feasible without real money |

Credit and caps (*verify* on the Console before C, per decision 9 of the design doc):

- New account: ₫7.75 M of credit until 2027-03-05, read on 05/12 before final1's Vertex usage was posted. Final1 is
  about 2.9 M for 19 trials plus 0.5-0.8 M for the last 5 (design §2.3 and §6), so about 4.0-4.4 M may remain. Option L
  fits only in the expected case, and the decided 2 M reserve for the second model is not there on top of B ≤ 1 M and
  C ≤ 4 M.
- The new account's Vertex cap is ₫6 M per month. December would hold final1 (~3.4-3.7 M) plus B and C (~2.9-4.4 M), so the
  cap would stop C unless it is raised within the remaining credit.
- Old account: credit ends 2026-12-17, about 1 M VND of December headroom, no disk (images rebuild in 5-8 h). It could
  carry B1 (≤ 0.65 M) and free the new account for C. That reverses decision 2, so it is a question, not a plan.
- If the credit cannot cover C, fall back to A2: v1 stays the submitted harness, and B's results appear in the
  writeup as an experiment.

Deadlines:

| Date | What |
|---|---|
| 2026-12-05 | Start the writeup outline and figures 1 and 3 from saved data |
| ~2026-12-09 | #9, #10, #12-#15 merged; B0, B1, B2 |
| ~2026-12-12 to 12-14 | Console figure for final1; C (29 tasks, ~1-2 days with built images) |
| 2026-12-17 | Old-account credit ends |
| ~2026-12-15 to 12-18 | Second model (pilot, then 29) |
| 2026-12-20 | Last run of any kind; harness frozen |
| 2027-01-03 | Internal deadline: Writeup submitted, repo public-ready, `kit check` "ready to submit" |
| 2027-01-05 23:59 UTC | Competition closes (time *unverified*) |
| 2027-03-05 | New-account credit ends (after the competition) |

## 7. Câu hỏi cho Nghiệp

1. **Chạy thêm hay viết luôn?** (a) chỉ viết (A/A2); (b) viết ngay song song với phương án L; (c) chạy đủ F rồi mới viết.
   Đề xuất: (b). Vòng 1 chấm bài viết, nên viết sớm; dữ liệu hiện có đủ cho phân tích lỗi và khung bài, nhưng thiếu
   model thứ hai (15 điểm) và ablation có kiểm soát, nên vẫn cần B, C và một model rẻ.
2. **Model thứ hai?** (a) `gpt-oss-120b`; (b) Gemini 4 Hydrogen; (c) không làm.
   Đề xuất: (a). Khác họ model, rẻ (trên leaderboard ~$0.11/bài so với ~$2.6 của Flash), và là model mặc định của harness mẫu ta sao chép. Cần H2 trước (cửa sổ 131 k token).
   Điểm của nó thấp (~0.04 trên leaderboard), nhưng tiêu chí chấm "thay đổi nào giúp mọi model", không chấm điểm cao.
   Chạy thử 3 bài trước để đo giá thật.
3. **I1 trong B: thử những mức effort nào?** (a) chỉ medium; (b) medium và low; (c) không thử.
   Đề xuất: (a), và chỉ sau bước B0 xác nhận proxy thật sự gửi `medium` (không bị nâng lên `high`). Trần 1 M không đủ cho
   low.
4. **Trần B 1 M VND có giữ không?** Đề xuất: giữ. Đủ cho B1 + B2 ở mức kỳ vọng; B2 chỉ chạy khi B1 tốn ≤ 0.5 M.
   Nếu anh muốn thêm nhánh low hoặc lặp riêng (I6), cần thêm khoảng 0.5-1.3 M.
5. **I6 lặp lại bao nhiêu lần?** Đề xuất: không lặp riêng. Giữ harness không đổi giữa B1 và C thì 5 bài B được chạy hai
   lần miễn phí; điểm nộp là một lần chạy đầy đủ, không chọn lần tốt nhất.
6. **Credit có đủ không, và nếu thiếu thì sao?** Đề xuất: đọc số final1 trên Console trước C (đúng quyết định 9). Nếu còn
   dưới ~3.5 M sau B: nâng trần Vertex tháng 12 trong phạm vi credit, hoặc chạy B1 trên tài khoản cũ trước 17/12 (đổi
   quyết định 2, mất 5-8 h build lại). Nếu vẫn thiếu cho C: quay về A2.
7. **Chấm lại bằng judge Claude Opus 5.5?** Đề xuất: không. Ban tổ chức chấm lại bằng judge chính thức; credit có thể
   không áp dụng cho Claude trên Vertex *(verify)*. Bài viết ghi rõ judge ta dùng.
8. **Xác nhận rubric trên Kaggle?** Đề xuất: có, trước khi chốt dàn ý. Anh (hoặc phiên chính qua Chrome đã đăng nhập) mở
   tab Overview và Rules, chụp phần Stage 1, rubric và hạn nộp; khoảng 5 phút. Hiện rubric chỉ có từ một nguồn thứ cấp.
9. **Công khai repo khi đóng cuộc thi?** Đề xuất: có, theo checklist private-to-public (gitleaks toàn lịch sử, denylist,
   ghi chú ADR) xong trước 03/01; cần chữ "yes" của anh. Nếu giữ private lúc nộp, theo nguồn thứ cấp phải cài GitHub
   App `ple-submission` (*unverified*).
10. **Bài nào cho phần walkthrough kỹ thuật (25 điểm)?** Đề xuất: seismic-diaphragm-shear (bài kết cấu, có số liệu ở ba
    lượt) hoặc cặp MEP routing (ví dụ "báo đã đạt, cổng kiểm tra vẫn trượt"). Anh góp một đoạn nhận xét như kỹ sư thì
    tiêu chí này mạnh hơn hẳn.
11. **Hạn nội bộ 03/01/2027 và ngừng chạy sau 20/12?** Đề xuất: có. Chừa 2 ngày cho lỗi nộp bài và hai tuần để viết.

## 8. Sources

All links returned HTTP 200 on 2026-12-05.

Official:

- Kaggle competition page (JavaScript shell; content not readable without a browser session):
  https://www.kaggle.com/competitions/physical-engineerings-last-exam and
  https://www.kaggle.com/competitions/physical-engineerings-last-exam/rules
- Organizer site: https://ple-bench.com, https://ple-bench.com/competition, https://ple-bench.com/competition/guide,
  https://ple-bench.com/leaderboard
- Organizer blog: https://cloud.google.com/blog/products/ai-machine-learning/introducing-physical-engineerings-last-exam-for-agents/
- Kit repository: https://github.com/google-research/ple, at commit `5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2`:
  - https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/README.md
  - https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/docs/rules.md
  - https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/docs/models.md
  - https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/docs/artifacts.md
  - https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/eval/README.md
  - https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/kit/README.md
  - https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/eval/dev_set.yaml
  - https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/kit/model_proxy/effort_default.py

Secondary (used only where the Kaggle page could not be read):

- Listing that cites the Kaggle rules: https://devgrantsdaily.com/items/2026-11-22-kaggle-physical-engineerings-last-exam/
- Deadline blog: https://iitianvibes.com/blog/deadline-desk/google-kaggle-agent-harness-physical-engineering-last-exam-2027/
- News post: https://digg.com/ai/l2maeg0x
- Official rubric and rules: Kaggle Overview tab (§0).

This repo: `docs/plan.md`, `docs/experiments.md`, `docs/failure-analysis-2026-12-04.md`, `docs/design-2026-12-05.md`
(§2.3 money, §6 options, §9 decisions), issues #9-#15. Run data: `runs/final1-partial-0905/` and
`runs/vm-2026-12-04/` (gitignored); per-task comparison computed from each trial's `result.json`
(`verifier_result.rewards.reward`, `agent_result.n_input_tokens`).

## 9. Nghiep's decisions (2026-12-05, S24)

| # | Decision |
|---|---|
| 1 | Start the writeup now and run option L in parallel (B → C → second model) |
| 2 | Second model: `gpt-oss-120b` (3-task pilot first) |
| 3 | I1: test effort `medium` only, after B0 confirms the proxy sends it |
| 4 | Keep the B cap at 1 M VND |
| 5 | I6: no separate repeat runs; one full exported run is submitted, never a best-of-N |
| 6 | If credit is short for C: raise the December Vertex cap within the remaining credit; else back to A2 |
| 7 | No re-grading with the official judge; the writeup names the judge used |
| 8 | Rubric verified on the Kaggle overview (§0) |
| 9 | Make the repo public before 2027-01-03 through the private-to-public checklist, with a final yes |
| 10 | Engineering-reasoning walkthrough: seismic-diaphragm-shear |
| 11 | "Làm nộp luôn": submit the Writeup as soon as it meets the minimum requirements, then edit and re-submit until the deadline (Kaggle allows it); each submit still gets Nghiep's yes |

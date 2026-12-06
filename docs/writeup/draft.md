# Count every token: a budget-aware agent harness for Physical-Engineering's Last Exam

Commit: `fddaad9d0cf13cc8d8007291e64bc6abcb124087` (tag `submission-final1`, branch `submission/final1`)
Repository: https://github.com/nghiep-pham-ecosys/ple-harness
Harness: `49acfeea8612d0d5b5d7b658b38943ce074ef0b4` (submitted, final run 1) · Ablation harness:
`f46cc74d3ee865623da80a8279f408076a710691` (run C) · Model: `google-cloud/gemini-3.8-flash` · Second model: not run

## Key finding

Most of an agent's input tokens on PLE buy nothing. A per-task token budget plus a prompt that makes the agent write
every deliverable early cut input tokens by 43 % (224.2 M to 128.7 M) on the 12 dev tasks two runs both finished,
while the mean score held (0.315 to 0.347).[^1] A second version that counts every model call, keeps the prompt small
and checks the package before stopping halved tokens again: on the 15 tasks both versions measured, input fell from
209.3 M to 107.0 M, lower on every task, while the score fell 18 % (3.229 to 2.632 points), within same-harness repeat
noise (Section 7). No task above 13 M input tokens ever scored more than 0.282.

**Which judge.** All scores are dev scores from the kit's `eval/run.py` with a local judge, `gemini-3.8-flash`, not
the official Claude Opus 5.5. 17 of the 29 dev tasks use the judge, and a Flash judge grading Flash output may favour
its own style, so the official judge may score them lower.

## 1. Setup

PLE gives an agent engineering documents (drawings, specifications, spreadsheets, models) and asks for deliverables
a licensed engineer would sign. A grader checks the files, often with hard gates; an LLM judge scores written parts.

| Run | Harness | Budget, effort | Tasks measured | Mean score | Input tokens |
|---|---|---|---|---|---|
| Dev run 1 | reference | none, high | 3 | 0.209 | 42.3 M |
| Dev run 2 | `0211ffa` | none, high | 16 of 29 | 0.173 of 29 | 341.5 M |
| Dev run 3 | `c855987` | 8 M, high | 8 | 0.080 | 53.0 M |
| **Final run 1 (submitted)** | `49acfee` | 14 M, high | 24 of 29 | **0.219 of 29** (0.264 of 24) | 261.1 M |
| Dev run B1 | `eed6740` | 10 M all calls, high | 5 | 0.203 | 34.5 M |
| Dev run B2 | `eed6740` | 10 M all calls, medium | 5 | 0.325 | 26.9 M |
| Run C | `f46cc74` | 10 M all calls, medium | 16 of 29 | 0.107 of 29 (0.194 of 16) | 112.3 M |

`eed6740` and `f46cc74` run the same `serve.py`. Run C lost 13 tasks to infrastructure (a full VM disk, one unbuilt
image). Artifacts must come from the submitted harness, so we submit `49acfee` with final run 1 and report run C as a
cost ablation.

## 2. The harness (Figure 1)

![Figure 1: architecture](fig/fig1_architecture.png)

We started from the kit's reference `custom-openai` harness (Apache 2.0): a loop that calls the model and runs its
tool calls in the task container. Every change is generic: no task names, no answers, no grader files.

- **Budget.** A task stops once its counted input passes a budget: 14 M in `49acfee`; 10 M with every call counted,
  in six phase shares, in `f46cc74`.
- **Write early.** The `49acfee` prompt: write `checklist.md` first, draft every deliverable at once, convert each
  source once, call a requirement met only if code checked it.
- **Observation masking.** Above 90 k prompt tokens, old tool output is cut. `f46cc74` cuts to 60 k in one pass,
  old tool arguments and reasoning text included.
- **Memory offloading.** Facts go to `notes.md` and the plan to `checklist.md`, which the agent re-reads instead of
  the history; `f46cc74` shows `notes.md` every 25 calls and after each compaction.
- **Packaging checks** (`f46cc74`). Checkpoints at 30, 50 and 80 % of budget or time, a note after 20 calls without a
  file write, and a check before finishing that each deliverable exists, opens and changed since its draft. New
  tools: `read_doc` converts a document once and caches it; `view_image` shows drawings to the model.

## 3. Insight and failure analysis

![Figure 3: failure breakdown](fig/fig3_failures.png)

Figure 3 classes each dev task from our trials' scores and verifier metrics. Infrastructure cost every run tasks: a
spend cap (run 2), image builds over 3,600 s (final run 1), a full VM disk (run C).[^2]

**More tokens meant lost, not closer.** In run 2, all 6 clean tasks above 13 M input scored 0.275 or less; two MEP
routing tasks used 68.4 M and 60.0 M for 0.

**A budget alone hurts; a budget with early writing helps.** Our clearest failed idea: run 3 added only an 8 M stop,
and 5 of 8 tasks ended with nothing gradable.

| Task | Run 1, no budget | Run 3, 8 M | Final run 1, 14 M + write early | Run C, 10 M + checks |
|---|---|---|---|---|
| wind-diaphragm-shear | 0.146 | 0.000 | 0.175 | 0.089 |
| seismic-diaphragm-shear | 0.240 | 0.000 | 0.255 | 0.205 |
| roof-deck-design | 0.240 | 0.000 | 0.186 | 0.200 |

Run 3 stopped before any deliverable existed; final run 1 wrote a first package by step 27, 15 and 15.[^3]

**The agent says "verified" when the grader says "failed".** In final run 1, 9 of the 20 tasks above 0 missed every
hard constraint (`hard_pass_rate` 0). Both MEP routing tasks failed the no-clash gate while their final messages
report zero clashes. Run C did not fix this (9 of 13 non-zero tasks). Self-checks test that files parse, not that the
engineering holds.

**Packaging, not engineering, explained half the zeros.** Two of final run 1's four zeros graded a draft: a 2 KB
placeholder zip and header-only CSV files, after 153 of 185 tool calls printed drawings as ASCII art.[^3] Hence the
packaging checks and `view_image`. In run C no task scored 0 for a missing or invalid deliverable, and one MEP routing
task rose from 0 to 0.607.

**The budget leaked.** `49acfee` did not count compaction calls: 46.2 M of 261.1 M input tokens (18 %), and 17 trials
passed 128 k prompt tokens (largest 273 k). In run C the budget held (largest task 10.1 M; largest prompt 117 k).

| Change | Tasks | Before | After | Verdict |
|---|---|---|---|---|
| 8 M stop (`c855987`) | 8 | 0.146-0.240 | 0 on 5 of 8 | failed |
| 14 M + write early (`49acfee`) | 12 | 0.315, 224.2 M | 0.347, 128.7 M | kept, submitted |
| Effort high to medium (B1 to B2) | 5 | 1.014, 34.5 M | 1.627, 26.9 M | kept for run C |
| Count all calls, masking, checks (`f46cc74`) | 15 | 3.229, 209.3 M | 2.632, 107.0 M | half the tokens; score within noise |

## 4. Engineering reasoning: one task, step by step

**The task (paraphrased).** seismic-diaphragm-shear asks for a delegated lateral-design submittal for the roof
diaphragm of a one-storey precast building: seismic forces, diaphragm shears, wall loads, chords and collectors,
within a cost cap, from partly conflicting documents. The output is a zip of five files: design record, CAD plan,
calculation workbook, constraint register and design basis memo.

**What the agent did** (final run 1: 142 model calls, 17.24 M input tokens, score 0.255):

1. Steps 1-14: read the task and templates, wrote `checklist.md`, zipped the templates as a draft. (Run 3 spent
   8.21 M tokens here and left nothing to grade.)
2. Steps 17-51: converted every document to text once, then read them.
3. Steps 52-55 and 92: hand checks of panel stiffness and tie-down force.
4. Steps 56-94: back to the criteria many times. The prompt passed 90 k tokens at call 56 and `notes.md` was never
   written, so facts were searched for again.
5. Steps 95-129: built its own finite-element model (a 24 × 18 grid of 10 ft elements, bars for chords and
   collectors), ran the load cases and sized deck zones against the cost table.
6. Steps 130-142: wrote and zipped the five files, checked that each file, key and sheet exists, and called the
   design "verified" and ready for construction.

**What the grader found:** a valid package with 70 % recall of the hard constraints, but `hard_pass_rate` 0 and
`hard_feasible_all_scenarios` false. Run C wrote `checklist.md`, `notes.md` and a first package by call 24 and used
8.0 M tokens, but scored 0.205, `hard_pass_rate` still 0: cheaper, not better engineered.

**Against an engineer's workflow.** An engineer fixes the code basis and load path first, bounds the answer with a
simple hand model, then refines. The agent bounded the wall demand by hand, then spent 35 steps on a custom model that
no step compares with a simple-span estimate. Its final check tested file format, not each hard constraint in every
load case.

> **[ENGINEER COMMENT: Nghiep to accept, edit or replace. 3 lines at most; delete this marker line.]**
> Suggested: "From an engineer's view, the first hour belongs to the document conflicts: which criteria revision and
> which seismic parameters govern changes the diaphragm force more than any refinement of the analysis model."
> Suggested: "For a one-storey rectangular diaphragm, a simple-span beam with chords and collectors bounds the shears
> well enough to size the deck zones; that time belonged to checking each hard constraint under every load case."

## 5. Cross-model generalizability

Not run: we dropped `gpt-oss-120b` (another family) on the 29 dev tasks for compute budget. By design, the budget,
masking, notes and packaging checks act on token counts and files, not on Gemini behaviour; `view_image` helps only a
model that reads images, and masking to 60 k is a precondition for its 131 k context window. Within one model,
reasoning effort acted as a second budget: medium beat high on 5 tasks with 22 % fewer tokens.

## 6. Efficiency and scaling

![Figure 2: score against input tokens](fig/fig2_score_cost.png)

The competition prices a task by its tokens at list price, cache reads included, so Figure 2 plots input tokens per
task. It shows a plateau: every score above 0.5 came below 7 M tokens, and above 13 M the best was 0.282. Final run 1
averaged 10.88 M input tokens per task (76 % cache reads); run C 7.02 M (89 %).

On the 5 B tasks, points per million input tokens were 0.0295 (final run 1), 0.0294 (B1), 0.0605 (B2) and 0.0323
(run C, B2's settings). We estimated from final run 1 that removing uncounted calls and prompt tokens above 90 k
would save at most 31 %. Run C saved 49 % on the shared tasks with as many calls (2,153 against 2,080): its mean
prompt fell from 82 k to 50 k tokens. The next point to measure is a budget below 10 M.

## 7. Limits

- One run per task and version. B2 and run C ran the same code and settings on 5 tasks: per-task scores moved by
  0.172 on average, up to 0.571 (landscape-sheet-revision, judge-graded, 0.23-0.92 across five runs); 0.072 without
  it. Roughly, a 15-task mean must move about 0.1 to beat this noise, so run C's score drop (0.04 per task) is not
  significant; its token cut is.
- Run C missed 13 tasks, on which final run 1 scored 3.115 points.

## 8. Reproduce

`uv run python eval/run.py <harness>` in the competition repository at the entry commit. On `main`,
`docs/writeup/fig/` rebuilds the figures and `stats.py` prints every number.

[^1]: `docs/writeup/fig/stats.py`, from each run's `results.json`, `serve.log` and verifier metrics.
[^2]: Each run's `results.json` `status`; causes in `docs/failure-analysis-2026-12-04.md`, `docs/experiments.md`.
[^3]: Final run 1 `agent/trajectory.json`, tabulated in `docs/design-2026-12-05.md` (table 2.1, W4).

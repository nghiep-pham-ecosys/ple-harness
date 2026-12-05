# Count every token: a budget-aware agent harness for Physical-Engineering's Last Exam

Commit: [TBD: 40-char SHA of the submitted harness commit]
Repository: [TBD: public repository URL]
Model: `google-cloud/gemini-3.8-flash` · Second model: [TBD: gpt-oss-120b] · Draft of 2026-12-05

## Key finding

Our biggest gain so far came from a per-task token budget plus a prompt that makes the agent write every
deliverable early, convert its sources once and check its own checklist. On the 12 dev tasks that both runs
finished, input tokens fell 43 % (224.2 M to 128.7 M) while the mean score held (0.315 to 0.347, inside single-run
noise). Score per million input tokens nearly doubled, from 0.0169 to 0.0323.[^1] On the 24
tasks the newer run completed, the ratio went from 0.0121 to 0.0243, but the older run lost 12 of those tasks to
infrastructure, so we lead with the 12-task number. The same runs show where budgets stop helping: above 13 M input
tokens the best score was 0.282, and a tight 8 M budget without the write-early prompt left 5 of 8 tasks with nothing
to grade.

**Which judge.** Every score here is a dev score from our own runs of the kit's `eval/run.py`, graded by a local
judge, `gemini-3.8-flash` (field `judge_model` in each trial's `verifier/grade.json`), not the official judge (Claude
Opus 5.5). Judge-graded tasks may score differently under the official judge. Each task ran once per version.

## 1. Setup

PLE gives an agent engineering documents (drawings, specifications, spreadsheets, models) and asks for deliverables
a licensed engineer would sign. A grader checks the files, often with hard gates; an LLM judge scores written parts.

| Run | Harness | Token budget | Tasks | Mean score | Input tokens |
|---|---|---|---|---|---|
| Dev run 1 | reference + model | none | 3 | 0.209 | not kept |
| Dev run 2 | `0211ffa` | none | 29, 13 cut by infrastructure | 0.173 | 341.5 M |
| Dev run 3 | `c855987` | 8 M | 8 | 0.080 | 53.0 M |
| Final run 1 | `49acfee` | 14 M | 29, 5 images not built | 0.219 (0.264 on 24 run) | 261.1 M |
| Run C | `main` | 10 M, every call | 29 | [TBD: run C] | [TBD: run C] |

## 2. The harness (Figure 1)

![Figure 1: architecture](fig/fig1_architecture.png)

We started from the kit's reference `custom-openai` harness (Apache 2.0): a loop that calls the model and runs its
tool calls in the task container. Every change is generic: no task names, no answers, no grader files.

- `c855987` stops a task once its counted input passes a token budget.
- `49acfee` sets the budget to 14 M with notes at 50 % and 85 %, and rewrites the system prompt: write
  `checklist.md` first, create every deliverable at once as a draft, convert each source once, record facts in
  `notes.md`, and call a requirement met only if code checked it.
- `main` fixes what final run 1 exposed: every model call counts toward a 10 M budget, compaction cuts the prompt
  to 60 k tokens in one pass, `notes.md` is shown every 25 calls, package checkpoints fire at 30, 50 and 80 % of
  budget or time, a note fires after 20 calls without a file write, and `view_image` shows drawings to the model.
  `read_doc` converts each document once and caches it, phase budgets split the 10 M across six stages, and before
  the agent may finish the harness checks that each deliverable exists, opens and changed since its draft. [TBD: run
  C on `main`]

## 3. Insight and failure analysis

![Figure 3: failure breakdown](fig/fig3_failures.png)

Figure 3 puts each dev task in one class, from our own trials' scores and verifier metrics. In dev run 2, 13 tasks
never got a fair run: the model proxy's spend cap answered 403, or the task never started.[^2] In final run 1, 5 task
images did not build within 3,600 s, so those tasks never ran: an infrastructure failure, not a harness one.

**More tokens meant lost, not closer.** On the 12 tasks run 2 finished cleanly, all 6 that used more than 13 M input
tokens scored 0.275 or less. The two MEP routing tasks used 68.4 M and 60.0 M tokens for a score of 0. In final run 1,
the 12 trials above 12 M scored at most 0.282 (Figure 2).

**A budget alone hurts; a budget with early writing helps.** This is our clearest failed idea. Run 3 added only an 8 M
stop, and 5 of 8 tasks ended with nothing gradable:

| Task | Run 1, no budget | Run 3, 8 M budget | Final run 1, 14 M + write-early prompt |
|---|---|---|---|
| wind-diaphragm-shear | 0.146 | 0.000 | 0.175 |
| seismic-diaphragm-shear | 0.240 | 0.000 | 0.255 |
| roof-deck-design | 0.240 | 0.000 | 0.186 |

The budgets differ, so this is not a clean ablation. Still, in run 3 the budget cut tasks off before any deliverable
existed, while final run 1 wrote a first package at steps 27, 15 and 15 of these three trajectories.[^3] [TBD: run C
at 10 M with the same prompt]

**The agent says "verified" when the grader says "failed".** In final run 1, 9 of the 20 tasks that scored above 0
missed every hard constraint (`hard_pass_rate` or `hard_rate` 0 in the verifier metrics). Both MEP routing tasks
failed the no-clash gate (`gate_1_no_hard_clash` false), yet both final messages report zero hard clashes. The
seismic task shows the same pattern (Section 4). The agent's self-checks test that files exist and parse, not that
the engineering holds.

**Packaging, not engineering, explains half the zeros.** Two of final run 1's four zeros graded a draft: a 2 KB
placeholder zip (`valid` 0) and five header-only CSV files (`NO_TAKEOFF`). In the second task, 153 of 185 tool calls
printed PNG drawings as ASCII art.[^3] These led to package checkpoints, the no-progress note and `view_image`.

**The budget leaked.** `49acfee` counted only the main calls. Compaction "notes" calls were billed but not counted:
46.2 M of 261.1 M input tokens (18 %), so 11 of 24 trials passed 14 M in total, up to 18.4 M. Compaction was set at
90 k tokens, yet 921 of 2,774 calls sent more, and 17 trials passed 128 k (largest 273 k): each compaction cut one old
tool result, while long tool arguments and reasoning text stayed. Both are fixed on `main`. [TBD: run C]

| Change (version) | Tasks | Before | After | Verdict |
|---|---|---|---|---|
| Budget stop at 8 M (`c855987`) | 8 | structural trio 0.146-0.240 | 0 on 5 of 8 | failed |
| 14 M budget + write-early prompt (`49acfee`) | 12 | 0.315, 224.2 M | 0.347, 128.7 M | kept |
| The rest of `main` (Section 2) | 29 | final run 1 | [TBD: run C] | pending |

## 4. Engineering reasoning: one task, step by step

**The task (paraphrased).** seismic-diaphragm-shear asks for a delegated lateral-design submittal for the roof
diaphragm of a one-storey precast building: seismic forces, diaphragm shears, wall loads, chords and collectors,
within a cost cap, from project documents that partly conflict. The output is one zip of five files: a design record,
a CAD plan, a calculation workbook, a constraint register and a design basis memo.

**What the agent did** (final run 1: 142 model calls, 17.24 M input tokens, score 0.255; steps from
`agent/trajectory.json`):

1. Steps 1-14: read the task and templates, wrote `checklist.md` (step 13) and zipped the templates as a draft
   package (step 14). In run 3 the same task spent 8.21 M tokens in 170 steps and left nothing to grade.
2. Step 17: one script converted every project document to text. Steps 18-51 read the converted files.
3. Steps 52-55 and 92: hand checks of panel stiffness and tie-down force, comparing isolated and connected wall
   panels.
4. Steps 56-94: back to the criteria and code extracts many times. The prompt passed 90 k tokens at call 56, and
   `notes.md` was never written, so facts were searched for again.
5. Steps 95-129: built its own finite-element model of the diaphragm (a 24 × 18 grid of 10 ft elements, with bar
   elements for chords and collectors), ran the load cases and sized deck zones against the cost table.
6. Steps 130-141: wrote the five files, zipped them and checked that every file, key and sheet exists (step 138).
7. Step 142: the final message calls every item "verified", every demand-to-capacity ratio at most 0.96, and the
   design ready for construction.

**What the grader found** (our trial's verifier metrics): a valid package and 70 % recall of the hard constraints in
the register, but `hard_pass_rate` 0 and `hard_feasible_all_scenarios` false.

**Against an engineer's workflow.** An engineer fixes the code basis and the load path first, bounds the answer with a
simple hand model, and then refines it. The agent found the governing documents and bounded the wall demand by hand.
It then spent 35 steps on a custom model, and we found no step that compares that model with a simple-span estimate.
Its final check tested file format, not whether each hard constraint held in every load case. The gap is the last
step of engineering judgment: checking the design against the criteria it claims to meet.

> [TBD: engineer comment by the author: how a licensed engineer would sequence this task, which document conflict
> matters most, and whether the custom model was warranted.]

## 5. Cross-model generalizability

[TBD: gpt-oss-120b] We will run `gpt-oss-120b`, from another model family, on the 29 dev tasks with the harness on
`main`, without exporting artifacts. Its context window is 131,072 tokens and final run 1 prompts reached 273 k, so
compaction to 60 k is a precondition. We expect the budget and packaging checks to help both models, and
`view_image` only a model that reads images.

| Harness | gemini-3.8-flash | gpt-oss-120b |
|---|---|---|
| `main` | [TBD: run C] | [TBD: gpt-oss-120b] |

## 6. Efficiency and scaling

![Figure 2: score against input tokens](fig/fig2_score_cost.png)

The competition prices a task by its tokens at list price, cache reads included, so Figure 2 plots input tokens per
task. It shows a plateau: every score above 0.5 came below 7 M tokens, and above 13 M the best was 0.282. Final run 1
averaged 10.88 M input tokens per task (76.0 % cache reads) and 4.63 M output tokens in all.

Headroom from the data we have: without the uncounted notes calls (46.2 M) and every token above a 90 k prompt
(34.1 M), final run 1 would have used at most 180.7 M input tokens instead of 261.1 M for the same calls, an upper
bound of 31 % fewer. `main` aims at that with a 10 M budget per task. [TBD: run C: measured tokens and score at 10 M;
list-price cost per task; a second budget point to mark the plateau]

## 7. Limits

- One run per task and version. On the 12 shared tasks, the per-task score moved by 0.054 on average and by up to
  0.351 between versions, so a 12-task mean change of 0.03 is within that noise.

## 8. Reproduce

`uv run python eval/run.py <harness>` in the competition repository; `docs/writeup/fig/` rebuilds the figures.

[^1]: `docs/writeup/fig/stats.py` prints every number here from the saved runs (each run's `results.json`, each
    trial's `serve.log` and verifier metrics; run 1 from `run1.log`).
[^2]: Run 2 `results.json` `status`; the 403 cause is in the proxy log (`docs/failure-analysis-2026-12-04.md`, class A).
[^3]: Final run 1 `agent/trajectory.json`, as tabulated in `docs/design-2026-12-05.md` (table 2.1 and W4).

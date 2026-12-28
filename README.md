# ple-harness

An agent harness for the Physical-Engineering's Last Exam (PLE) benchmark, built for the
[Kaggle PLE competition](https://www.kaggle.com/competitions/physical-engineerings-last-exam).
PLE has 85 engineering tasks (29 public dev tasks, 56 hidden test tasks); the harness drives a model
through each task over the PLE serve protocol and is graded on the deliverables it writes.

## Status (2026-12-28)

**Submitted.** The Stage 1 entry went in on Kaggle on 2026-12-06 (ple-harness#25): the writeup
(`docs/writeup/draft.md`) and entry commit `fddaad9`, tag
[`submission-final1`](https://github.com/nghiep-pham-ecosys/ple-harness/tree/submission-final1). No competition score
or rank is recorded here. No further run is planned.

**Two harness versions.** The entry is harness `49acfee`: a 14 M input-token budget and a prompt that writes
deliverables early. `main` holds the later version: every model call counted against a 10 M budget, one-pass
compaction, notes and package checkpoints, a no-progress note, `view_image`, `read_doc`, the deliverable check, phase
budgets and an optional reviewer pass. `main` is not the submitted harness.

**Measured** on the 29 public dev tasks with `gemini-3.8-flash` as model and as local judge (the official judge is
Claude Opus 5.5). A task without a result counts 0 in the mean of 29.

| Run | Harness | Tasks measured | Mean of 29 | Mean of measured | Input tokens | Record |
|---|---|---|---|---|---|---|
| Final run 1, 2026-12-04/05 (submitted) | `49acfee` | 24 | 0.219 | 0.264 | 261.1 M | `docs/writeup/draft.md` §1; `artifacts/manifest.json` at the tag |
| Run C, 2026-12-05 | `f46cc74` | 16 | 0.107 | 0.194 | 112.3 M | `docs/experiments.md`; `artifacts/manifest.json` |

On the 15 tasks both runs measured, run C used 51 % of the input tokens (107.0 M against 209.3 M) and scored 2.632
points against 3.229. Smaller runs are in `docs/experiments.md`.

**Not built or not measured**

- No run measured all 29 dev tasks: 5 task images did not build in time (final run 1), and a VM disk filled (run C).
- No second model ran. The `gpt-oss-120b` run kit exists; its pilot was dropped to save compute budget.
- The reviewer pass (`REVIEW_PASS`) has unit tests only and was off in every run. The other features on `main` ran
  only together, so no run shows the effect of one of them alone.
- The run-kit guards and the 401/403 message added after run C have not run on a real VM.
- Costs are token-based estimates; the billed cost of final run 1 and run C is not recorded.

**Known limits**

- One run per task and version. Repeats of the same code moved a task's score by 0.172 on average (5 tasks), so run
  C's lower score is within noise.
- The agent often reports success when hard constraints fail: 9 of the 20 non-zero tasks in final run 1 met none.
- Raw run folders are not in the repo, so a clone cannot rebuild figures 2 and 3 or rerun `stats.py`.

## Starting point

The first commit copies the `custom-openai` reference harness (`serve.py`, `taskbridge.py`) from
[google-research/ple](https://github.com/google-research/ple) at commit `5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2`, under the
Apache License 2.0. Changes from that point are in the git history. See `NOTICE`.

## Layout

| Path | What |
|---|---|
| `submission.yaml` | Entry name, the `google-cloud/<id>` model the harness calls, install and serve commands |
| `serve.py`, `taskbridge.py` | The harness: a WebSocket server on `$PORT` |
| `tests/` | Unit tests: a fake OpenAI-compatible endpoint and a fake task session, no model call |
| `artifacts/` | Dev-set outputs exported by `eval/run.py` (never edited by hand) |
| `docs/` | Plan, experiment log, design, run kit runbook, submitted writeup |

## Run

Checks and dev runs use the competition repository (`google-research/ple`), cloned outside this repo:

```bash
uv run python -m kit check ../ple-harness
uv run python eval/run.py ../ple-harness
```

Harness settings are environment variables set in `submission.yaml` (`COMPACT_AT_TOKENS`,
`COMPACT_TARGET_TOKENS`, `TOKEN_BUDGET`, `VIEW_IMAGE`, `READ_DOC`, `DELIVERABLE_CHECK`, `PHASE_BUDGETS`,
`REVIEW_PASS`); the `serve.py` docstring lists them all.

Cloud dev runs on one GCE VM (run C with export, or the `gpt-oss-120b` second model with `--no-export`) follow
`docs/runbook-second-model.md` with `scripts/vm-second-model.sh`.

Unit tests need the packages in `requirements.txt` and call no model:

```bash
uv run --no-project --python 3.12 --with-requirements requirements.txt python -m unittest discover -s tests -v
```

No API key is ever stored here. Model URLs and keys come from the environment or an `--env-file` kept
outside the repo.

## Licence

Apache License 2.0 (`LICENSE`).

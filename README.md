# ple-harness

An agent harness for the Physical-Engineering's Last Exam (PLE) benchmark, built for the
[Kaggle PLE competition](https://www.kaggle.com/competitions/physical-engineerings-last-exam).
PLE has 85 engineering tasks (29 public dev tasks, 56 hidden test tasks); the harness drives a model
through each task over the PLE serve protocol and is graded on the deliverables it writes.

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
| `docs/` | Plan, experiment log, writeup draft |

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

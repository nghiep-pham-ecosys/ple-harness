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
- Run 2: all 29 dev tasks on e2-standard-16 (2 slots), harness 0211ffa. Started 2026-12-03 ~15:00 +07; the first download of 26 tasks hit Hugging Face rate limits (HTTP 429) and is retrying.

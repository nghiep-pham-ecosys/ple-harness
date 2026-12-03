# Experiments

One entry per dev run: date, commit, model, tasks, score, cost, notes.

## 2026-12-03 baseline setup

- Runner: GCE VM e2-standard-8 (8 vCPU, 32 GB, 300 GB pd-balanced), us-central1-a, Docker + Harbor 0.20.0.
- Model: `google-cloud/gemini-3.8-flash` through `kit/model_proxy` (Vertex AI, the VM's service account).
- Judge: `JUDGE_MODEL=gemini-3.8-flash` (not the leaderboard's Claude Opus 5.5 judge; organizers re-score).
- `kit check`: build, model, listen, smoke and mcp stages pass with the unchanged reference harness.
- Run 1: 3 structural `checks` tasks (wind-diaphragm-shear, seismic-diaphragm-shear, roof-deck-design). Result: pending.

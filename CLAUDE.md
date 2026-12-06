# ple-harness: agent notes

An agent harness for the Kaggle PLE competition (Physical-Engineering's Last Exam). Rules: see `../../CLAUDE.md`.

- Competition rules first: never read dev graders or reference files from the harness, never hard-code task answers,
  never edit `artifacts/` by hand, and keep `model_api` equal to the model actually called (`docs/rules.md` upstream).
- No paid API (P5): a dev run that bills a Google Cloud project or any API needs Nghiep's yes with the cost first.
- No keys in the repo: `local.env` and any `--env-file` live outside it.
- The repo is public since 2026-12-06 (Nghiep's yes, ADR 0003): never commit keys, account ids or personal data.

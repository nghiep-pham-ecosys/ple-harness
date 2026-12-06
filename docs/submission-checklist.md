# Kaggle submission checklist (Stage 1 Writeup)

Status: written 2026-12-06 for ple-harness#25. Nothing here has been submitted, pushed or run in the cloud.
Who does each step: **MS** = main session (Claude Code orchestrator), **N** = Nghiep. Submitting needs Nghiep's yes
(ADR 0003, P8).

Sources: the Kaggle Overview as read on 2026-12-05 (`docs/competition-fit-2026-12-05.md` §0 and §9) and the kit's
`docs/artifacts.md` at `5cf736f`. Form labels not in those sources are marked *(verify on the form)*.

## What the competition asks for

| Requirement | Where it is | State |
|---|---|---|
| Writeup ≤ 2,000 words | `docs/writeup/draft.md` | 1,884 words without markdown symbols (1,950 by `wc -w`), with the §4 placeholder |
| Repo URL and the 40-character entry commit SHA at the top | first lines of `draft.md` | URL filled; SHA is filled at step 4 (the commit does not exist yet) |
| 3 figures: architecture, score against cost, failure breakdown on the 29 dev tasks | `docs/writeup/fig/fig1_architecture.png`, `fig2_score_cost.png`, `fig3_failures.png` | done |
| Media Gallery cover image | `docs/writeup/fig/cover.png` (1280 × 720) | done |
| Entry commit: `submission.yaml`, `serve.py`, Apache-2.0 or MIT licence, unpacked `artifacts/` from `eval/run.py` | branch `submission/final1` (step 2) | to build |
| Entry passes `kit artifacts` and `kit check` | step 3 | `kit artifacts` dry run passed (below); `kit check` see decision D2 |
| A private repo needs the `ple-submission` GitHub App; the repo must be public at close | step 5 and step 9 | to do |
| Kaggle identity verification (the page showed "Verify now") | step 0 | to do |
| Deadline | 2027-01-05 23:59 UTC (06/01 06:59 ICT); internal deadline 2027-01-03 | |

## Decisions for the main session

**D1. Which commit is the entry.** Nghiep's S25 decision: the submitted run is final run 1 (harness `49acfee`, mean
of 29 0.219). `main` does not hold it: `main`'s `artifacts/` is the run C import (16 of 29 tasks, harness `f46cc74`),
and `49acfee` holds no `artifacts/`. A kit artifact folder must come from the harness in the same commit
(`manifest.json` records a digest of every tracked file except `artifacts/`).

| Option | Entry commit | `kit artifacts` | Dev score | Stage 2 runs |
|---|---|---|---|---|
| **A (recommended, matches D1)** | new branch `submission/final1` = `49acfee` + final run 1's `artifacts/` | accepted, harness `same`, 24 of 29 usable, 5 missing (dry run 2026-12-06) | 0.219 | `49acfee`: 14 M budget, effort high |
| B | a `main` commit (`f46cc74` agent + later docs) with run C's `artifacts/` | accepted with a warning: "the harness changed after these artifacts were made" (docs changed since `f46cc74`; checked on this branch), 16 of 29 usable | 0.107 | `f46cc74`: 10 M budget, effort medium, about half the tokens |

The writeup is written for option A: it names `49acfee` as the submitted harness and `f46cc74` as the ablation.
Option B would need §1, §3 and the top lines rewritten. Trade-off to note: Stage 2 ranks on score and cost, and
`f46cc74` used about half the tokens per task at a score within noise (writeup §7), but its dev artifacts cover only
16 tasks and finishing them needs a cloud run, which Nghiep ruled out on 06/12.

**D2. `kit check` on the entry commit.** `kit check` builds the harness in Docker and calls the model once (the
`model` stage, through the kit's model proxy on Vertex), so it bills a little and needs the run credentials.
`49acfee` passed `kit check` on 04/12 (`runs/final1-full/final1.log`, line 1), and option A adds only `artifacts/`.
Recommendation: skip it, or run it once only after Nghiep's yes. `kit artifacts` (git only, no cost) is enough to show
the artifacts match.

## Steps, in order

0. **N: Kaggle identity verification.** Kaggle → the competition page → "Verify now" (as shown on 05/12). Do it first:
   verification can take time.

1. **MS: confirm D1 (option A) and D2.**

2. **MS: build the entry commit** (option A). Local only; the kit copies the run's artifacts with
   `kit artifacts --from`. `$WS` is the workspace root and `$KIT` the local clone of the competition repository
   (`google-research/ple` at `5cf736f`); the run data is the gitignored `runs/` folder of the main checkout:

   ```bash
   git -C $WS/projects/ple-harness worktree add $WS/.tmp-session/wt/S25-entry -b submission/final1 49acfee
   cd $KIT && uv run python -m kit artifacts --from $WS/projects/ple-harness/runs/final1-full/ple/runs/final1 $WS/.tmp-session/wt/S25-entry
   git -C $WS/.tmp-session/wt/S25-entry add -A artifacts
   git -C $WS/.tmp-session/wt/S25-entry commit -m "chore: final run 1 dev artifacts" -m "Refs ple-harness#25"
   ```

   What is uploaded for final run 1: the folder `runs/final1-full/ple/runs/final1/artifacts/` (24 task folders,
   `manifest.json`, `.gitattributes`, `.gitignore`; 34 MiB), copied by the kit into `artifacts/` of the entry. No zip:
   an archive is refused. The manifest records commit `49acfeea8612d0d5b5d7b658b38943ce074ef0b4`, `dirty: false`.

3. **MS: check the entry.** `cd $KIT && uv run python -m kit artifacts --json <entry worktree>`.
   Expect `accepted: true`, provenance `harness: same`, `dev_set: same`, counts `ok 24, missing 5`, and one warning
   for the 5 tasks without a folder (engineers-estimate-check, footing-settlement-verification,
   solar-supplemental-review, solar-witness-test-package, pre-application-capacity-response). The same command on a
   scratch clone gave exactly this on 2026-12-06. Then `git status` must be clean.

4. **MS: push and record the SHA.** Push only the branch `submission/final1` (never merge it into `main`: `main` keeps
   run C's artifacts). Keep the branch forever; a tag such as `entry-final1` on the same commit protects it from a
   branch cleanup. Copy `git -C <entry worktree> rev-parse HEAD` (40 characters) into the `Commit:` line of the
   writeup text, and in a follow-up PR into `docs/writeup/draft.md`.

5. **N: GitHub App for a private repo.** While the repo is private, install the `ple-submission` GitHub App on
   `nghiep-pham-ecosys/ple-harness` only (GitHub → the app's page named on the Kaggle submission form → Install →
   Only select repositories). *(verify on the form: the app name and where Kaggle links it)*

6. **N: engineer comment.** In `docs/writeup/draft.md` §4, accept, edit or replace the two suggested sentences (3 lines
   at most) and delete the marker line. The word count stays under 2,000 if the comment is ≤ 90 words.

7. **N (MS can prepare the text): fill the Kaggle Writeup** *(verify each label on the form)*:

   | Field | Value |
   |---|---|
   | Title | Count every token: a budget-aware agent harness for Physical-Engineering's Last Exam |
   | Subtitle | A token budget, a write-early prompt and context management cut input tokens by half at the same dev score |
   | Media Gallery / cover | upload `docs/writeup/fig/cover.png` |
   | Body | paste `docs/writeup/draft.md` from the `Commit:` line down (the title goes in the Title field) |
   | Figures | upload `fig1_architecture.png`, `fig3_failures.png`, `fig2_score_cost.png`; replace the three `fig/...png` links in the body with the uploaded image links (relative paths do not render on Kaggle) |
   | Repository link | https://github.com/nghiep-pham-ecosys/ple-harness |
   | Commit SHA | the 40 characters from step 4, also on the body's first line |
   | Licence | Apache-2.0 (`LICENSE` in the entry commit) |

   In the preview, check: the three images show; the tables render; the footnotes (`[^1]`) render, else turn them into
   a short "Sources" list; the word count is ≤ 2,000.

8. **N: submit** (after N says yes in a Claude Code session). Kaggle allows editing and re-submitting until the
   deadline (decision 11 of `docs/competition-fit-2026-12-05.md` §9), so submit as soon as steps 0-7 are done.

9. **Before 2027-01-03: make the repo public** (needs Nghiep's yes, ADR 0003): full-history gitleaks scan, denylist
   scan of every commit (the `submission/final1` branch included), an ADR note, then the visibility change. After
   that the GitHub App from step 5 is no longer needed.

## Mismatches to know

- The writeup describes both harness versions. Figure 1 marks what is in `49acfee` (solid boxes) and what only
  `f46cc74` adds (dashed). The figures and `stats.py` live on `main`, not in the entry commit.
- `docs/experiments.md` compares run C with final run 1 "on the same 16 tasks" (3.100 against 3.229, 54 % of the
  input). Final run 1 did not run one of those 16 (footing-settlement-verification, image not built), so the writeup
  uses the 15 tasks both runs measured: 2.632 against 3.229 with 51 % of the input (107.0 M against 209.3 M).
- `submission.yaml` on `main` comments say "medium is the setting for run C"; the entry (`49acfee`) runs effort
  high. Both are described in the writeup's run table.

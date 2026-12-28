# Kaggle submission checklist (Stage 1 Writeup)

Status: done on 2026-12-06 (ple-harness#25). The entry branch and tag are pushed, the writeup was submitted on Kaggle, and
the repo is public. The text below is the checklist as written before the push; its "to do" states are not updated.
Who does each step: **MS** = main session (Claude Code orchestrator), **N** = Nghiep. Submitting needs Nghiep's yes
(ADR 0003, P8).

Sources: the Kaggle Overview as read on 2026-12-05 (`docs/competition-fit-2026-12-05.md` §0 and §9) and the kit's
`docs/artifacts.md` at `5cf736f`. Form labels not in those sources are marked *(verify on the form)*.

## What the competition asks for

| Requirement | Where it is | State |
|---|---|---|
| Writeup ≤ 2,000 words | `docs/writeup/draft.md` | 1,943 by `wc -w` with the SHA filled (1,950 before; 1,884 without markdown symbols), with the §4 placeholder |
| Repo URL and the 40-character entry commit SHA at the top | first lines of `draft.md` | both filled: `fddaad9d0cf13cc8d8007291e64bc6abcb124087` (tag `submission-final1`) |
| 3 figures: architecture, score against cost, failure breakdown on the 29 dev tasks | `docs/writeup/fig/fig1_architecture.png`, `fig2_score_cost.png`, `fig3_failures.png` | done |
| Media Gallery cover image | `docs/writeup/fig/cover.png` (1280 × 720) | done |
| Entry commit: `submission.yaml`, `serve.py`, Apache-2.0 or MIT licence, unpacked `artifacts/` from `eval/run.py` | branch `submission/final1`, tag `submission-final1` (step 2) | built locally 2026-12-06; push at step 4 |
| Entry passes `kit artifacts` and `kit check` | step 3 | `kit validate` and `kit artifacts` passed on the entry commit (2026-12-06); `kit check` skipped (D2) |
| A private repo needs the `ple-submission` GitHub App; the repo must be public at close | step 5 and step 9 | to do |
| Kaggle identity verification (the page showed "Verify now") | step 0 | to do |
| Deadline | 2027-01-05 23:59 UTC (06/01 06:59 ICT); internal deadline 2027-01-03 | |

## Decisions for the main session

Both decided by Nghiep on 2026-12-06 (S25): D1 = option A, D2 = skip `kit check`.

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

1. **MS: confirm D1 (option A) and D2.** Done: Nghiep's yes on 2026-12-06 (S25).

2. **MS: build the entry commit** (option A). Done 2026-12-06, local only. `$WS` is the workspace root and `$KIT` the
   local clone of the competition repository (`google-research/ple` at `5cf736f`); the run data is the gitignored
   `runs/` folder of the main checkout. Commands as run:

   ```bash
   git -C $WS/projects/ple-harness worktree add $WS/.tmp-session/wt/S25-ple-sub -b submission/final1 49acfee
   cd $KIT && uv run python -m kit artifacts --from $WS/projects/ple-harness/runs/final1-full/ple/runs/final1 $WS/.tmp-session/wt/S25-ple-sub
   git -C $WS/.tmp-session/wt/S25-ple-sub add -A artifacts
   git -C $WS/.tmp-session/wt/S25-ple-sub commit -m "chore: final1 submission artifacts" -m "Refs ple-harness#25"
   git -C $WS/.tmp-session/wt/S25-ple-sub tag -a submission-final1 -m "Kaggle Stage 1 entry: harness 49acfee + final run 1 dev artifacts (24 of 29 tasks)"
   ```

   Result: entry commit `fddaad9d0cf13cc8d8007291e64bc6abcb124087` on branch `submission/final1` (parent `49acfee`,
   adds only `artifacts/`: 285 files), annotated tag `submission-final1` on the same commit.

   The upload folder: the kit copied `runs/final1-full/ple/runs/final1/artifacts/` (24 task folders,
   `manifest.json`, `.gitattributes`, `.gitignore`; 34 MiB) into `artifacts/` of the entry commit, unpacked. The
   competition reads that folder from the entry commit; no zip (an archive is refused). The manifest records commit
   `49acfeea8612d0d5b5d7b658b38943ce074ef0b4`, `dirty: false`.

3. **MS: check the entry.** Done 2026-12-06 on the committed entry, no Docker and no model call:
   `cd $KIT && uv run python -m kit validate <entry worktree>` gave `ok: ple-harness, google-cloud/gemini-3.8-flash
   (Gemini 3.8 Flash); egress none`. `uv run python -m kit artifacts --json <entry worktree>` gave `accepted: true`,
   provenance `manifest: ok`, `harness: same`, `dev_set: same`, `edited: []`, counts `ok 24, missing 5`, and one
   warning for the 5 tasks without a folder (engineers-estimate-check, footing-settlement-verification,
   solar-supplemental-review, solar-witness-test-package, pre-application-capacity-response). `git status` is clean.

4. **MS: push and record the SHA.** Push only the branch `submission/final1` and the tag `submission-final1`
   (never merge the branch into `main`: `main` keeps run C's artifacts). Keep both forever; the tag protects the
   commit from a branch cleanup. The SHA `fddaad9d0cf13cc8d8007291e64bc6abcb124087` is in the `Commit:` line of
   `docs/writeup/draft.md` (ple-harness#25). Before the push, see the gitleaks note under "Mismatches to know": the
   repo's pre-push hook blocks this commit as it stands.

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
- `docs/experiments.md` compared run C with final run 1 "on the same 16 tasks" (3.100 against 3.229, 54 % of the
  input). Final run 1 did not run one of those 16 (footing-settlement-verification, image not built). Fixed on
  2026-12-06 to the 15 tasks both runs measured, as in the writeup: 2.632 against 3.229 with 51 % of the input
  (107.0 M against 209.3 M).
- gitleaks reports 8 findings in the entry commit, all in task-environment files the agent copied into two
  deliverables (permission-to-operate-memo, backfeed-energization-reply): `files/app/tools/.apps_data/` database
  dumps of the task's own Wiki.js and OpenProject sandboxes (a signing key, an API key) and
  `files/app/output/.helpers_cache/db_diff.txt` (password and token fields). They come from the benchmark's task
  image, not from this project. The pre-push hook (`.githooks/pre-push`) blocks the push, and the step 9
  full-history scan will report them too. A `.gitleaksignore` or config file in the entry commit would change the
  harness digest (`harness: same` would fail), and editing `artifacts/` would show up as `edited`. The push needs a
  decision by the main session or Nghiep: for example a one-off scan config passed outside the repo, or a reviewed
  push without the hook. CI does not run on this branch (`ci.yml` runs on pull requests and on `main`).
- `submission.yaml` on `main` comments say "medium is the setting for run C"; the entry (`49acfee`) runs effort
  high. Both are described in the writeup's run table.

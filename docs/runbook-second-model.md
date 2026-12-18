# Runbook: dev runs on one GCE VM, both modes (`gemini-full` and the `gpt-oss` second model)

This runbook and `scripts/vm-second-model.sh` cover both run modes on any Google Cloud project (ple-harness#32). The
names say "second model" because the issue named them first.

| Mode | Model | Tasks | Export | What it is for |
|---|---|---|---|---|
| `gemini-full --pilot` | `google-cloud/gemini-3.8-flash` (the committed `submission.yaml`) | 1 | off (`--no-export`) | gate before run C |
| `gemini-full` | `google-cloud/gemini-3.8-flash` (the committed `submission.yaml`) | 29 | on | run C: the `artifacts/` we submit |
| `gpt-oss --pilot` | `google-cloud/gpt-oss-120b` | 3 | off (`--no-export`) | gate: real cost and behaviour per task |
| `gpt-oss` | `google-cloud/gpt-oss-120b` | 29 | off (`--no-export`) | cross-model table (rubric criterion 3) |

Every command is one line. Nothing here was run when this file was written: no cloud call, no model call. Prices,
quotas and times marked *(verify)* were not checked against a live page or Console today.

## Inputs

Four inputs are required by every action, as flags or environment variables. The script stops with a message when
one is missing or still holds a `<placeholder>`.

| Placeholder | Flag / variable | What |
|---|---|---|
| `<PROJECT>` | `--project` / `PROJECT` | the project that runs the VM and pays for Vertex AI |
| `<ACCOUNT>` | `--account` / `ACCOUNT` | the gcloud account that owns `<PROJECT>` (`gcloud auth list` shows it) |
| `<BUCKET>` | `--bucket` / `BUCKET` | the bucket that holds `final1-images.tar.zst` (~20 GiB) and `final1-images.txt`; it may sit in another project |
| `<ZONE>` | `--zone` / `ZONE` | a zone in the bucket's region, for example `us-central1-a` (same region: no transfer charge *(verify)*) |
| `<BUCKET_ACCOUNT>` | `--bucket-account` | only for `grant` and `revoke`: an account that may change the bucket's IAM (default `<ACCOUNT>`) |

Set them once per shell. The array form works in bash and in zsh:

```bash
K=(--project <PROJECT> --account <ACCOUNT> --bucket <BUCKET> --zone <ZONE>)
G=(--project <PROJECT> --zone <ZONE> --account <ACCOUNT>)
```

`K` feeds the script; `G` feeds a gcloud command typed by hand.

Then every action is `scripts/vm-second-model.sh <action> "${K[@]}" [--mode ...]`, run from the repo root. Optional
flags: `--vm NAME` (default `ple-run`), `--trials N` (default 2), `--hard-stop-min N`, `--run-name NAME`,
`--harness-ref REF` (default `HEAD`), `--keep-on`. Environment overrides: `MACHINE` (default `e2-custom-12-49152`),
`DISK_GB` (250), `DISK_TYPE` (`pd-balanced`), `MAX_RUN` (`30h`), `LOCAL_BUILD_SEC` (10800), `BUILD_JOBS` (2),
`PILOT_TASKS`, `UNBUILT_TASKS`.

`plan` prints what a mode will do and calls nothing. Every `launch` and `run` prints the same plan first:

```bash
scripts/vm-second-model.sh plan "${K[@]}" --mode gpt-oss --pilot
```

## Lessons (from runs B1 and B2)

1. **Launch long work with `systemd-run --user` under linger.** In B1, `setsid nohup` inside a `gcloud compute ssh
   --command` died when the ssh session closed. `setup` and `push` run `sudo loginctl enable-linger "$USER"`;
   `vm-load` and `launch` start a user unit (`ple-load`, `ple-<run>`) that outlives the ssh session.
2. **Never pass gcloud flags through one string variable in zsh.** zsh does not word-split an unquoted
   `$P="--project x --zone y"`, so gcloud gets one wrong argument. Use an array, `G=(--project <PROJECT> --zone
   <ZONE>)` and `"${G[@]}"` (bash and zsh), or write the flags out. The script uses a bash array.
3. **Guards, not notes (ple-harness#43).** `setup` checks `docker buildx version` and installs the buildx plugin when
   it is missing; `run` starts with `preflight` (buildx again, then the pilot gate). A full run of a mode refuses to
   start unless a clean pilot of the same mode wrote `~/pilot-<mode>.json` on the VM less than 24 h ago;
   `--no-pilot-check` skips the gate and says so in the log. After `eval/run.py`, `scripts/runguard.py refusals` scans
   the proxy log and the run folder for refused model calls (401/403, spend cap, quota, budget) and prints them as
   `WARN PROXY-REFUSED` lines next to `RUN-DONE`; `serve.py` writes a `MODEL-REFUSED` line when the endpoint answers
   401 or 403. A pilot with a refused call or a non-zero exit is not marked.

## Shared setup

Do these once per VM. Steps 1-4 need nobody's money beyond the VM; step 5 is a Console step.

**1. Budget and alerts (Console, before any run).** Billing → Budgets & alerts → Create budget. Scope: project
`<PROJECT>`, services Vertex AI and Compute Engine. Amount: the approved cap for the run. Alerts at 50, 90 and
100 %. A budget only alerts; it does not stop spend. The hard limits are the harness's `TOKEN_BUDGET` (10 M input
tokens per task), the pilot gate below, the VM's hard stop and its maximum run duration. If the account has a
Vertex AI spend cap of its own (the design doc's §2.3 lists one), set it to the approved amount too *(verify where
the Console shows it)*.

**2. Create the VM.**

```bash
scripts/vm-second-model.sh create "${K[@]}"
```

It creates `ple-run`: `e2-custom-12-49152` (12 vCPU, 48 GB, as final1), a 250 GB `pd-balanced` boot disk (the SSD
quota seen on the old account; pd-balanced to cut the image build time that skipped tasks on pd-standard, design §3 W6),
Debian 12, the `cloud-platform` scope (Vertex AI and Cloud Storage through the VM's service account), and
`--max-run-duration 30h --instance-termination-action STOP` as a safety stop *(verify the flag on the installed
gcloud)*. The run itself also stops the VM (hard stop at start, power-off at the end).

**3. Read access on the image bucket.** The bucket's owner grants the VM's service account `Storage Object Viewer`
on `<BUCKET>`:

```bash
scripts/vm-second-model.sh grant "${K[@]}" --bucket-account <BUCKET_ACCOUNT>
```

It reads the service account from the VM and runs `gcloud storage buckets add-iam-policy-binding gs://<BUCKET>
--member serviceAccount:<VM_SERVICE_ACCOUNT> --role roles/storage.objectViewer`. In the Console instead: Cloud
Storage → Buckets → `<BUCKET>` → Permissions → Grant access → the service account shown by `gcloud compute instances
describe ple-run "${G[@]}" --format='value(serviceAccounts[0].email)'` → role Storage Object Viewer. Remove it after
the last run with `revoke`.

**4. Install, copy the harness, restore the images.**

```bash
scripts/vm-second-model.sh push "${K[@]}"
scripts/vm-second-model.sh vm-setup "${K[@]}"
scripts/vm-second-model.sh vm-load "${K[@]}"
scripts/vm-second-model.sh status "${K[@]}" --run-name load
```

- `push` sends this script and the harness at `--harness-ref` (default `HEAD`) as a git bundle, so `~/ple-harness`
  on the VM is a git clone at that commit (`eval/run.py` records the commit in the export). It installs git if
  missing and turns on linger.
- `vm-setup` installs Docker (get.docker.com) and checks that `docker buildx version` answers, zstd, uv, Harbor 0.20.0 with `websockets`, and clones the kit to
  `~/ple` at `5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2`. It adds the user to the `docker` group and restarts the user's
  systemd manager so units get that group.
- `vm-load` streams `gs://<BUCKET>/final1-images.tar.zst` through `zstd -d` into `docker load` (no copy on disk), then
  checks every tag in `final1-images.txt`. Expect 20-60 min *(verify)*. `LOAD-DONE n of n images present` is the
  pass line. A read error means step 3 is missing.

**5. Enable gpt-oss-120b (gpt-oss mode only).** Console → Vertex AI → Model Garden → search `gpt-oss-120b` → model
card → Enable, and accept the terms. The kit proxy calls `vertex_ai/openai/gpt-oss-120b-maas` at location `global`
(`kit/model_proxy/config.yaml` at the pinned commit). Google's model page lists the id `gpt-oss-120b-maas`, the
`global` endpoint, text input and output only (no images), and Standard PayGo [1]. Check the quota: IAM & Admin →
Quotas, filter `gpt-oss` *(verify the quota name)*. Vertex AI (`aiplatform.googleapis.com`) must be enabled on
`<PROJECT>`; for `gemini-full` the same applies to Gemini 3.8 Flash.

**6. Write `~/ple/local.env` on the VM by hand.** It never enters a repo and is never copied home (`fetch` leaves it
on the VM). Open it with `gcloud compute ssh ple-run "${G[@]}"` and `nano ~/ple/local.env`:

```
MODEL_PROXY_URL=http://localhost:4000
MODEL_PROXY_KEY=<output of: openssl rand -hex 24>
HF_TOKEN=<a Hugging Face read token with access to the PLE dataset, from the password manager>
JUDGE_MODEL=gemini-3.8-flash
```

`JUDGE_MODEL=gemini-3.8-flash` keeps the judge of final1, B1 and B2, so the tables compare like with like (decision 7:
no official-judge re-grade). The run exports `VERTEXAI_PROJECT=<PROJECT>` itself and refuses to start when the VM's
project is not `<PROJECT>`.

**7. Missing images.** Four task images never built in final1: engineers-estimate-check,
footing-settlement-verification, solar-supplemental-review and pre-application-capacity-response. A full run (either
mode) builds them before any trial, `BUILD_JOBS` (2) at a time, with `LOCAL_BUILD_SEC` 10800 (the kit's
`eval/run.py` default is 3600; the script sets it in the VM's kit copy). Each image gets a `BUILT <task> <s>` or
`NOT-BUILT` line in `~/build-<run>.log`. If any other image is missing, the run stops with `BUILD-STOP` and powers off:
a new dataset commit changes every image tag, and a silent 29-image rebuild would cost hours. Add a task to
`UNBUILT_TASKS` only when you expect it to build. The pilot allows no missing image.

## Mode `gpt-oss`: settings

`gpt-oss` rewrites only the VM's copy of `submission.yaml`. The repo keeps `model_api: google-cloud/gemini-3.8-flash`,
the Stage 2 target: the rules want `model_api` to match the model the harness calls, and committed `artifacts/` to
come from that model [2].

How the model is chosen: `eval/run.py` has no model flag for an entry. It reads `model_api` from `submission.yaml`,
and the kit passes the part after `google-cloud/` to the harness as `MODEL_NAME` [3][4]. The local proxy serves all
eleven `google-cloud` models under those names [3], so `model_api: google-cloud/gpt-oss-120b` makes `serve.py` call
`gpt-oss-120b` with no code change. The VM copy is dirty, and `--no-export` keeps the entry's `artifacts/` untouched
[5].

| Variable | gemini-full (as committed) | gpt-oss | Why |
|---|---|---|---|
| `model_api` | `google-cloud/gemini-3.8-flash` | `google-cloud/gpt-oss-120b` | the model under test |
| `COMPACT_AT_TOKENS` | 90000 | **80000** | see below |
| `COMPACT_TARGET_TOKENS` | 60000 | **50000** | stays under 2/3 of the threshold, so one pass holds |
| `MAX_OUTPUT_TOKENS` | 32000 (default) | **16000** | see below |
| `VIEW_IMAGE` | 1 | **0** | gpt-oss-120b on Vertex takes text only [1] |
| `REASONING_EFFORT` | unset (high) | **high** | written out; the kit proxy and `serve.py` both default gpt-oss to high [3] |
| `TOKEN_BUDGET` | 10000000 | 10000000 | same cap per task |
| `READ_DOC`, `DELIVERABLE_CHECK`, `PHASE_BUDGETS`, `REVIEW_PASS` | as committed | as committed | same harness |

Why these values. gpt-oss-120b has a 131,072-token window. `serve.py` compacts when the last reported prompt passes
`COMPACT_AT_TOKENS`, so the next prompt can overshoot by one turn of tool results: in B1 the threshold was 90,000 and
the largest prompts were 92,000-112,000 tokens (`docs/experiments.md`). With the committed values, 112,000 + 32,000
output tokens = 144,000, over the window; `serve.py` recovers from a context-length 400 (`remedy()`: fewer output
tokens, then a forced compaction), but each recovery wastes a call. With 80,000 and 16,000: about 80,000 + 22,000
overshoot + 16,000 output + 1,024 margin ≈ 119,000, which leaves ~12,000 tokens for a heavier turn and for the
tokenizer difference. 16,000 output tokens is 10 times the mean reply of final1 (3.77 M output / 2,307 calls ≈ 1,600).
After the window is learned from an error, `serve.py` also lowers the threshold and the output limit itself.

`serve.log` lines to check in the pilot: `context: compacted` (prompt sizes stay under ~110 k), no
`context_length_exceeded`, no `view_image`, and `model call:` lines with reasoning effort accepted (an effort 400 would
show the harness dropping it). The model page lists "Thinking: not supported" [1]; gpt-oss reasons by its own chat
template, so whether Vertex honours `reasoning_effort` is *unverified*.

## Mode `gpt-oss --pilot` (the gate)

Tasks: landscape-sheet-revision (judge rubric), fire-solve-convergence and wind-diaphragm-shear (checks). All three
ran in final1 and B1, so their images exist and B1 gives a Gemini reference on the same harness.

```bash
scripts/vm-second-model.sh launch "${K[@]}" --mode gpt-oss --pilot
scripts/vm-second-model.sh status "${K[@]}" --mode gpt-oss --pilot
scripts/vm-second-model.sh fetch "${K[@]}" --mode gpt-oss --pilot
```

`launch` prints the plan, starts unit `ple-gpt-oss-pilot`, and returns. The run sets a hard stop at 360 min, starts
the kit proxy, checks the images, runs `kit check` (its model stage is the first gpt-oss call), then `eval/run.py
--no-export --tasks <3> --trials 2`, and powers off 3 min after `RUN-DONE`. `fetch` starts the VM, copies
`ple/runs/gpt-oss-pilot`, the logs and the VM's `submission.yaml` to `runs/gpt-oss-pilot/` (gitignored), and stops the
VM again. Env files stay on the VM.

Gate before the 29-task run (all must hold):

1. `kit check` passed and all 3 tasks have a `result.json` with a score (0 is fine; a crash is not).
2. No context-length 400 in `serve.log`; largest prompt under ~120 k.
3. Measured cost per task × 29 + ~0.2 M VND for the VM fits the approved cap. Use the token count now and the
   Console figure once it posts (next section).

## Mode `gpt-oss` (29 tasks)

```bash
scripts/vm-second-model.sh launch "${K[@]}" --mode gpt-oss
scripts/vm-second-model.sh fetch "${K[@]}" --mode gpt-oss
```

Hard stop 1,200 min. Builds the 4 missing images first, then all 29 tasks with `--no-export`. Results go to
`runs/gpt-oss-full/`.

## Mode `gemini-full` (run C, with export)

```bash
scripts/vm-second-model.sh launch "${K[@]}" --mode gemini-full --pilot
scripts/vm-second-model.sh launch "${K[@]}" --mode gemini-full
scripts/vm-second-model.sh fetch "${K[@]}" --mode gemini-full
```

- The run refuses to start unless the VM copy is clean and `model_api` is `google-cloud/gemini-3.8-flash`: an export
  must come from the submitted harness unchanged. Push the exact commit to submit (`--harness-ref <SHA>`). Effort or
  other settings for C are changed by a commit first, never on the VM.
- Hard stop 1,440 min. Builds the 4 missing images, then runs the 29 tasks and exports into the VM's
  `~/ple-harness/artifacts/`.
- `fetch` brings home `runs/c-gemini-full/` with `ple/runs/c-gemini-full` and `ple-harness/artifacts`. Commit
  `artifacts/` in a PR with the kit's own copy step from a local kit checkout: `uv run python -m kit artifacts
  <repo> --from <fetched run folder>`, then `uv run python -m kit artifacts <repo>` to check it [5]. Never edit
  `artifacts/` by hand.

## Cost check

The Cloud Billing API may be disabled on `<PROJECT>`, so read cost in the Console: Billing → Reports → Projects =
`<PROJECT>`, Services = Vertex AI (and Compute Engine), Group by = SKU, time range = the run's days. Vertex usage
shows up after about 24 h.

Right after a run, estimate from tokens. Sum the trials' tokens (paths and field names as in B1's `result.json`):

```bash
python3 -c "import json,glob,sys; r=[json.load(open(p)).get('agent_result') or {} for p in glob.glob(sys.argv[1]+'/**/result.json',recursive=True)]; i=sum(x.get('n_input_tokens') or 0 for x in r); o=sum(x.get('n_output_tokens') or 0 for x in r); print(f'{i/1e6:.2f} M in, {o/1e6:.2f} M out')" runs/gpt-oss-pilot
```

Estimates *(verify every price on the Vertex AI pricing page and the Console)*:

| Run | Tokens | Model cost | VM | Wall time |
|---|---|---|---|---|
| gpt-oss pilot (3 tasks) | 5-10 M input and 0.1-0.4 M output per task (B1 on Gemini: 6.9 M input per task; 10 M cap) | at ~$0.15 per M input and ~$0.60 per M output *(verify)*, no cache discount assumed: $0.8-1.7 per task ≈ 20,000-45,000 VND; 3 tasks ≈ 0.06-0.14 M VND | ~3-4 h with setup and image load ≈ 40,000 VND | 1.5-3 h run |
| gpt-oss full (29 tasks) | as above | ≈ 0.6-1.3 M VND | 4 builds (≤ 6 h at 2 at a time, likely less on pd-balanced) + ~8 h of tasks ≈ 0.1-0.15 M VND | 10-16 h |
| gemini-full (29 tasks) | 6-9 M input per task | 2.3-3.4 M VND at 13,000 VND per M (competition-fit §6) | as above | 10-16 h |

- Judge calls (Gemini 3.8 Flash on 17 judge-graded tasks) are small next to the agent's tokens *(unverified)*.
- The leaderboard shows ~$0.11 per task for gpt-oss-120b with the reference harness (competition-fit §7); our harness
  may spend far more, so the pilot's measured figure replaces these rows.
- VM rate: e2 at ~$0.40/h for 12 vCPU + 48 GB, about 10,500 VND/h (design §2.3) *(verify)*. The 250 GB pd-balanced
  disk costs about $25 per month (~21,000 VND per day) even while the VM is stopped *(verify)*.
- If the gpt-oss full run does not fit the cap at the pilot's measured cost, run fewer tasks (for example the 12
  judge-free `checks` tasks) and say so in the writeup.

## Teardown

```bash
scripts/vm-second-model.sh stop "${K[@]}"
scripts/vm-second-model.sh revoke "${K[@]}" --bucket-account <BUCKET_ACCOUNT>
scripts/vm-second-model.sh delete "${K[@]}"
```

Delete the VM (and its disk) only after `fetch` and after Nghiep decides; keeping the disk keeps the loaded images
(~21,000 VND per day *(verify)*). Check in the Console that no VM and no disk remain in `<PROJECT>` (Compute Engine →
VM instances, Disks) and remove the budget if it was made for this run only.

## Sources

1. Google Cloud, "gpt-oss-120b" model page (Vertex AI, OpenAI models), read 2026-12-05:
   https://docs.cloud.google.com/vertex-ai/generative-ai/docs/maas/openai/gpt-oss-120b (model id
   `gpt-oss-120b-maas`; "Global: `global`"; image input "Not supported"; "Thinking: Not supported").
2. `google-research/ple` `docs/rules.md`, Fair play, at `5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2`:
   https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/docs/rules.md
3. `docs/models.md` and `kit/model_proxy/config.yaml` at the same commit:
   https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/docs/models.md and
   https://github.com/google-research/ple/blob/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2/kit/model_proxy/config.yaml
4. `kit/models.py` (`MODEL_NAME` is the model id) and `eval/run.py` (no model flag for an entry; `LOCAL_BUILD_SEC`
   3600; images tagged by content hash and reused) at the same commit.
5. `eval/README.md` (`--no-export`, `--out`, `--trials`) and `docs/artifacts.md` at the same commit.

The pinned commit is the one this repo copied (README) and the one `vm-setup` checks out.

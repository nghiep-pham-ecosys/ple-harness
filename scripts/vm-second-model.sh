#!/usr/bin/env bash
# Run kit for a PLE dev run on one GCE VM, on any Google Cloud project (ple-harness#32).
#
# Two modes (--mode):
#   gemini-full   29 dev tasks with the committed submission.yaml (Gemini), export ON: artifacts for submission;
#                 --pilot runs 1 task with export OFF.
#   gpt-oss       google-cloud/gpt-oss-120b, export OFF (--no-export); --pilot runs 3 tasks, else all 29.
# A full run refuses to start unless a clean pilot of the same mode finished on the VM within 24 h
# (scripts/runguard.py; --no-pilot-check skips it, for a pilot of this exact kit that ran elsewhere).
#
# Actions. On your machine (they call gcloud with --project/--zone/--account):
#   plan      print the plan for the mode and the inputs; no cloud call
#   create    create the VM (250 GB pd-balanced, cloud-platform scope, max run duration as a safety stop)
#   grant     give the VM's service account read access on --bucket (run it as the bucket owner: --bucket-account)
#   push      copy this script and the harness commit (git bundle) to the VM, enable linger
#   vm-setup  run "setup" on the VM over ssh (a few minutes)
#   vm-load   run "load" on the VM as a systemd user unit (log ~/load.log; follow it with status --run-name load)
#   launch    start "run" on the VM as a systemd user unit (survives the ssh session) and return
#   status    show the VM state and the last lines of the run log
#   fetch     start the VM if it is stopped, copy the run home to runs/<name>/, stop the VM
#   revoke    remove the bucket read access that grant added
#   stop | delete
# On the VM:
#   setup     install Docker with buildx (checked), zstd, uv, Harbor 0.20.0 and the kit at the pinned commit
#   load      docker load the saved task images from gs://<bucket>/<images>.tar.zst
#   preflight the checks "run" starts with: docker buildx, and the pilot gate for a full run
#   run       preflight, check images (build the missing ones), kit check, eval/run.py, scan for refused model
#             calls (WARN PROXY-REFUSED), mark a clean pilot, power off
#
# Required inputs, as flags or environment variables: --project/PROJECT, --account/ACCOUNT, --bucket/BUCKET,
# --zone/ZONE. The script stops with a message when one is missing.
#
# Lessons kept here (docs/runbook-second-model.md, "Lessons"):
# - Launch long runs with `systemd-run --user` under linger. `setsid nohup` inside an ssh command died when the ssh
#   session closed.
# - gcloud flags live in a bash array ("${G[@]}"), never in one string variable: zsh does not word-split an unquoted
#   string, so a flag string reaches gcloud as one argument.
set -uo pipefail

KIT_COMMIT=5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2
KIT_URL=https://github.com/google-research/ple
HARBOR_VERSION=0.20.0
GPT_OSS_MODEL=google-cloud/gpt-oss-120b
GEMINI_MODEL=google-cloud/gemini-3.8-flash
PILOT_TASKS_DEFAULT=landscape-sheet-revision,fire-solve-convergence,wind-diaphragm-shear
# images final1 never built (eval/run.py's 3,600 s limit on pd-standard); "run" builds them with LOCAL_BUILD_SEC
UNBUILT_TASKS=${UNBUILT_TASKS:-engineers-estimate-check,footing-settlement-verification,solar-supplemental-review,pre-application-capacity-response}

die() { echo "error: $*" >&2; exit 2; }
usage() { sed -n '2,32p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }

ACTION=${1:-}
[ -n "$ACTION" ] || usage 2
shift
case "$ACTION" in -h|--help|help) usage 0 ;; esac

PROJECT=${PROJECT:-}; ACCOUNT=${ACCOUNT:-}; BUCKET=${BUCKET:-}; ZONE=${ZONE:-}
MODE=${MODE:-}; PILOT=${PILOT:-0}; PILOT_CHECK=${PILOT_CHECK:-1}
VM=${VM:-ple-run}
MACHINE=${MACHINE:-e2-custom-12-49152}
DISK_GB=${DISK_GB:-250}
DISK_TYPE=${DISK_TYPE:-pd-balanced}
MAX_RUN=${MAX_RUN:-30h}
IMAGES=${IMAGES:-final1-images}
TRIALS=${TRIALS:-2}
LOCAL_BUILD_SEC=${LOCAL_BUILD_SEC:-10800}
BUILD_JOBS=${BUILD_JOBS:-2}
HARD_STOP_MIN=${HARD_STOP_MIN:-}
RUN_NAME=${RUN_NAME:-}
HARNESS_REF=${HARNESS_REF:-HEAD}
BUCKET_ACCOUNT=${BUCKET_ACCOUNT:-}
POWER_OFF=${POWER_OFF:-1}
PLE_DIR=${PLE_DIR:-$HOME/ple}
HARNESS_DIR=${HARNESS_DIR:-$HOME/ple-harness}
ENV_FILE=${ENV_FILE:-$HOME/ple/local.env}

while [ $# -gt 0 ]; do
  case "$1" in
    --project) PROJECT=${2:-}; shift 2 ;;
    --account) ACCOUNT=${2:-}; shift 2 ;;
    --bucket) BUCKET=${2:-}; shift 2 ;;
    --zone) ZONE=${2:-}; shift 2 ;;
    --mode) MODE=${2:-}; shift 2 ;;
    --pilot) PILOT=1; shift ;;
    --no-pilot-check) PILOT_CHECK=0; shift ;;
    --vm) VM=${2:-}; shift 2 ;;
    --trials) TRIALS=${2:-}; shift 2 ;;
    --hard-stop-min) HARD_STOP_MIN=${2:-}; shift 2 ;;
    --run-name) RUN_NAME=${2:-}; shift 2 ;;
    --harness-ref) HARNESS_REF=${2:-}; shift 2 ;;
    --bucket-account) BUCKET_ACCOUNT=${2:-}; shift 2 ;;
    --keep-on) POWER_OFF=0; shift ;;
    -h|--help) usage 0 ;;
    *) die "unknown flag: $1 (see --help)" ;;
  esac
done

missing=()
[ -n "$PROJECT" ] || missing+=("--project/PROJECT")
[ -n "$ACCOUNT" ] || missing+=("--account/ACCOUNT")
[ -n "$BUCKET" ] || missing+=("--bucket/BUCKET")
[ -n "$ZONE" ] || missing+=("--zone/ZONE")
[ ${#missing[@]} -eq 0 ] || die "missing required input(s): ${missing[*]}"
case "$PROJECT$ACCOUNT$BUCKET$ZONE" in *'<'*|*'>'*) die "an input still holds a <placeholder>" ;; esac
BUCKET=${BUCKET#gs://}; BUCKET=${BUCKET%/}
BUCKET_ACCOUNT=${BUCKET_ACCOUNT:-$ACCOUNT}

needs_mode() {
  case "$MODE" in
    gemini-full|gpt-oss) ;;
    "") die "missing --mode (gemini-full or gpt-oss)" ;;
    *) die "unknown --mode $MODE (gemini-full or gpt-oss)" ;;
  esac
}

# Per-mode settings. gemini-full keeps the committed submission.yaml as it is (export must come from the submitted
# harness); gpt-oss rewrites the VM's copy only.
mode_settings() {
  needs_mode
  if [ "$MODE" = gemini-full ] && [ "$PILOT" = 1 ]; then
    # a pilot of the exact mode and harness, one task, export off: it never writes the entry's artifacts/
    MODEL_API=$GEMINI_MODEL; EXPORT=0; TASKS=${PILOT_TASKS:-${PILOT_TASKS_DEFAULT%%,*}}; EXPECTED_MISSING=""
    SETTINGS=()
    : "${RUN_NAME:=c-gemini-pilot}"; : "${HARD_STOP_MIN:=360}"
  elif [ "$MODE" = gemini-full ]; then
    MODEL_API=$GEMINI_MODEL; EXPORT=1; TASKS=${C_TASKS:-}; EXPECTED_MISSING=$UNBUILT_TASKS
    # C_TASKS splits run C across accounts: each part exports its own tasks, and the kit's export merges task folders
    # into the entry's artifacts/ without touching the others (kit/export.py into_entry); keep the harness commit equal
    if [ -n "$TASKS" ]; then
      EXPECTED_MISSING=$(tr ',' '\n' <<<"$UNBUILT_TASKS" | grep -Fx -f <(tr ',' '\n' <<<"$TASKS") | paste -sd, -)
    fi
    SETTINGS=()  # as committed: COMPACT_AT_TOKENS 90000, COMPACT_TARGET_TOKENS 60000, TOKEN_BUDGET 10000000
    : "${RUN_NAME:=c-gemini-full}"; : "${HARD_STOP_MIN:=1440}"
  else
    MODEL_API=$GPT_OSS_MODEL; EXPORT=0
    # 131,072-token window: compaction at 80,000 (B1 prompts overshot the threshold by up to 22,000) plus at most
    # 16,000 output tokens leaves ~10,000 tokens of room; gpt-oss takes no image input on Vertex, so view_image is off
    SETTINGS=(REASONING_EFFORT=high VIEW_IMAGE=0 MAX_OUTPUT_TOKENS=16000 COMPACT_AT_TOKENS=80000
              COMPACT_TARGET_TOKENS=50000 TOKEN_BUDGET=10000000)
    if [ "$PILOT" = 1 ]; then
      TASKS=${PILOT_TASKS:-$PILOT_TASKS_DEFAULT}; EXPECTED_MISSING=""
      : "${RUN_NAME:=gpt-oss-pilot}"; : "${HARD_STOP_MIN:=360}"
    else
      TASKS=""; EXPECTED_MISSING=$UNBUILT_TASKS
      : "${RUN_NAME:=gpt-oss-full}"; : "${HARD_STOP_MIN:=1200}"
    fi
  fi
}

print_plan() {
  echo "PLAN $ACTION $(date -u +%FT%TZ)"
  echo "  project=$PROJECT zone=$ZONE account=$ACCOUNT bucket=$BUCKET vm=$VM"
  echo "  vm: $MACHINE, ${DISK_GB} GB $DISK_TYPE, max run duration $MAX_RUN, power-off at the end=$POWER_OFF"
  [ -n "$MODE" ] || return 0
  mode_settings
  echo "  mode=$MODE pilot=$PILOT model_api=$MODEL_API export=$([ "$EXPORT" = 1 ] && echo on || echo 'off (--no-export)')"
  echo "  tasks=${TASKS:-all 29 dev tasks} trials=$TRIALS run=$RUN_NAME hard_stop=${HARD_STOP_MIN} min"
  echo "  images=gs://$BUCKET/$IMAGES.tar.zst build_limit=${LOCAL_BUILD_SEC} s per image, $BUILD_JOBS at a time"
  echo "  images that may be missing and get built: ${EXPECTED_MISSING:-none}"
  if [ "$PILOT" = 1 ]; then echo "  pilot: a clean finish (exit 0, no refused model call) writes ~/pilot-$MODE.json on the VM"
  elif [ "$PILOT_CHECK" = 1 ]; then echo "  pilot gate: needs ~/pilot-$MODE.json on the VM, written by a clean pilot < 24 h ago"
  else echo "  pilot gate: SKIPPED (--no-pilot-check)"; fi
  if [ ${#SETTINGS[@]} -gt 0 ]; then echo "  submission.yaml env on the VM copy: ${SETTINGS[*]}"; else
    echo "  submission.yaml: as committed (no change)"; fi
}

# ---------------------------------------------------------------- your machine
G=(--project "$PROJECT" --zone "$ZONE" --account "$ACCOUNT")
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/.." && pwd)
RUNGUARD=${RUNGUARD:-$HERE/runguard.py}  # next to this script: scripts/ here, ~ on the VM (push copies both)

ssh_vm() { timeout "${SSH_TIMEOUT:-900}" gcloud compute ssh "$VM" "${G[@]}" --command "$1" 2>&1 | grep -v 'private SSH'; }
wait_ssh() {
  for _ in $(seq 1 30); do
    timeout 30 gcloud compute ssh "$VM" "${G[@]}" --command true >/dev/null 2>&1 && return 0
    sleep 10
  done
  die "no ssh to $VM after 5 min"
}
vm_status() { gcloud compute instances describe "$VM" "${G[@]}" --format='value(status)' 2>/dev/null; }
start_vm() {
  [ "$(vm_status)" = RUNNING ] || gcloud compute instances start "$VM" "${G[@]}" --quiet || die "cannot start $VM"
  wait_ssh
}
vm_sa() {
  gcloud compute instances describe "$VM" "${G[@]}" --format='value(serviceAccounts[0].email)' \
    || die "cannot read the service account of $VM"
}

do_create() {
  print_plan
  gcloud compute instances create "$VM" "${G[@]}" --machine-type "$MACHINE" \
    --boot-disk-size "${DISK_GB}GB" --boot-disk-type "$DISK_TYPE" \
    --image-family debian-12 --image-project debian-cloud --scopes cloud-platform \
    --max-run-duration "$MAX_RUN" --instance-termination-action STOP || die "create failed"
  vm_status
}

do_grant() {
  local sa; sa=$(vm_sa)
  [ -n "$sa" ] || die "$VM has no service account"
  echo "grant roles/storage.objectViewer on gs://$BUCKET to the VM service account (as $BUCKET_ACCOUNT)"
  gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" --member "serviceAccount:$sa" \
    --role roles/storage.objectViewer --account "$BUCKET_ACCOUNT" --format='value(etag)' || die "grant failed"
}

do_revoke() {
  local sa; sa=$(vm_sa)
  gcloud storage buckets remove-iam-policy-binding "gs://$BUCKET" --member "serviceAccount:$sa" \
    --role roles/storage.objectViewer --account "$BUCKET_ACCOUNT" --format='value(etag)' || die "revoke failed"
}

do_push() {
  local tmp sha
  sha=$(git -C "$REPO" rev-parse --verify "$HARNESS_REF^{commit}") || die "no commit $HARNESS_REF in $REPO"
  [ -z "$(git -C "$REPO" status --porcelain)" ] || echo "note: $REPO has local changes; only commit $sha is sent"
  tmp=$(mktemp -d)
  git -C "$REPO" branch -f run-on-vm "$sha" >/dev/null
  git -C "$REPO" bundle create "$tmp/harness.bundle" run-on-vm >/dev/null 2>&1 || die "git bundle failed"
  git -C "$REPO" branch -D run-on-vm >/dev/null
  cp "$0" "$tmp/vm-second-model.sh"
  cp "$RUNGUARD" "$tmp/runguard.py" || die "no $RUNGUARD"
  start_vm
  gcloud compute scp "$tmp/harness.bundle" "$tmp/vm-second-model.sh" "$tmp/runguard.py" "$VM:/tmp/" "${G[@]}" \
    || die "scp failed"
  rm -rf "$tmp"
  ssh_vm "set -e; command -v git >/dev/null || sudo apt-get install -y -q git >/dev/null; \
sudo loginctl enable-linger \"\$USER\"; cp /tmp/vm-second-model.sh /tmp/runguard.py ~/; \
rm -rf ~/ple-harness; git clone -q -b run-on-vm /tmp/harness.bundle ~/ple-harness; \
git -C ~/ple-harness log -1 --format='harness %H'; loginctl show-user \"\$USER\" -p Linger"
  echo "pushed harness $sha"
}

inputs() { printf '%s ' --project "$PROJECT" --account "$ACCOUNT" --bucket "$BUCKET" --zone "$ZONE"; }

do_vm_setup() {
  start_vm
  SSH_TIMEOUT=1800 ssh_vm "bash \$HOME/vm-second-model.sh setup $(inputs)"
}

do_vm_load() {
  start_vm
  ssh_vm "systemd-run --user --collect --unit ple-load -p StandardOutput=append:\$HOME/load.log \
-p StandardError=append:\$HOME/load.log bash \$HOME/vm-second-model.sh load $(inputs) && sleep 20 && tail -5 \$HOME/load.log"
}

do_launch() {
  needs_mode
  print_plan
  local args unit
  unit="ple-$RUN_NAME"
  args=(bash "\$HOME/vm-second-model.sh" run --mode "$MODE" --project "$PROJECT" --account "$ACCOUNT"
        --bucket "$BUCKET" --zone "$ZONE" --trials "$TRIALS" --hard-stop-min "$HARD_STOP_MIN" --run-name "$RUN_NAME")
  [ "$PILOT" = 1 ] && args+=(--pilot)
  [ "$PILOT_CHECK" = 1 ] || args+=(--no-pilot-check)
  [ "$POWER_OFF" = 1 ] || args+=(--keep-on)
  start_vm
  # systemd-run --user under linger: the unit outlives the ssh session (setsid nohup did not)
  ssh_vm "loginctl show-user \"\$USER\" -p Linger | grep -q yes || sudo loginctl enable-linger \"\$USER\"; \
systemd-run --user --collect --unit $unit ${C_TASKS:+-E C_TASKS=$C_TASKS} -p StandardOutput=append:\$HOME/$RUN_NAME.log \
-p StandardError=append:\$HOME/$RUN_NAME.log ${args[*]} && sleep 20 && systemctl --user is-active $unit; \
tail -15 \$HOME/$RUN_NAME.log"
}

do_status() {
  [ -z "$MODE" ] || mode_settings
  : "${RUN_NAME:?give --mode (and --pilot) or --run-name}"
  local s; s=$(vm_status); echo "VM $VM: ${s:-not found}"
  [ "$s" = RUNNING ] && ssh_vm "systemctl --user is-active ple-$RUN_NAME; tail -8 \$HOME/$RUN_NAME.log; df -h / | tail -1"
  return 0
}

do_fetch() {
  mode_settings
  local dest="$REPO/runs/$RUN_NAME" extra=""
  [ "$EXPORT" = 1 ] && extra=ple-harness/artifacts
  mkdir -p "$dest"
  start_vm
  # env files stay on the VM: the tar names only run output, logs and the VM copy of submission.yaml
  SSH_TIMEOUT=1200 ssh_vm "sudo shutdown -c 2>/dev/null; cd ~ && tar czf /tmp/$RUN_NAME.tgz ple/runs/$RUN_NAME \
$RUN_NAME.log proxy-$RUN_NAME.log build-$RUN_NAME.log ple-harness/submission.yaml $extra 2>/dev/null; \
ls -la /tmp/$RUN_NAME.tgz"
  timeout 1800 gcloud compute scp "$VM:/tmp/$RUN_NAME.tgz" "$dest/" "${G[@]}" || die "copy failed; VM left running"
  (cd "$dest" && tar xzf "$RUN_NAME.tgz" && rm "$RUN_NAME.tgz" && du -sh "$dest")
  grep -E 'PASS|FAIL|WARN|RUN-' "$dest/$RUN_NAME.log" | tail -20
  gcloud compute instances stop "$VM" "${G[@]}" --quiet
  vm_status
}

# ---------------------------------------------------------------- on the VM
# check_buildx: docker buildx must answer, or no task image builds (S23). $DOCKER may be "sudo docker".
check_buildx() {
  local out
  if out=$(${DOCKER:-docker} buildx version 2>&1); then echo "BUILDX-OK ${out%%$'\n'*}"; return 0; fi
  echo "error: docker buildx is missing (${out%%$'\n'*}): BuildKit cannot build a task image without it." >&2
  echo "  install: sudo apt-get install -y docker-buildx-plugin   (Docker's apt repo, as get.docker.com sets up)" >&2
  echo "       or: sudo apt-get install -y docker-buildx          (Debian/Ubuntu docker.io)" >&2
  echo "  then check: docker buildx version" >&2
  return 2
}

# preflight: what "run" checks before it schedules the hard stop or starts the proxy
do_preflight() {
  needs_mode
  check_buildx || exit 2
  if [ "$PILOT" = 1 ]; then echo "PILOT-RUN this run is the pilot of --mode $MODE"
  elif [ "$PILOT_CHECK" = 0 ]; then echo "WARN pilot gate skipped by --no-pilot-check"
  else python3 "$RUNGUARD" pilot-check --marker "$HOME/pilot-$MODE.json" --mode "$MODE" || exit 2
  fi
}

on_vm() { curl -s -m 2 -H 'Metadata-Flavor: Google' "http://metadata.google.internal/computeMetadata/v1/$1"; }

check_vm_project() {
  local meta; meta=$(on_vm project/project-id)
  [ -n "$meta" ] || die "not on a GCE VM (no metadata server)"
  [ "$meta" = "$PROJECT" ] || die "this VM belongs to another project than --project; stop and check the account"
}

do_setup() {
  check_vm_project
  set -e
  sudo apt-get update -q && sudo apt-get install -y -q git curl zstd ca-certificates python3 >/dev/null
  command -v docker >/dev/null || curl -fsSL https://get.docker.com | sudo sh
  # BuildKit without the buildx component builds no task image (S23: a whole run unmeasured); get.docker.com ships
  # docker-buildx-plugin, a distro docker.io needs docker-buildx
  if ! DOCKER="sudo docker" check_buildx >/dev/null 2>&1; then
    sudo apt-get install -y -q docker-buildx-plugin >/dev/null 2>&1 || sudo apt-get install -y -q docker-buildx >/dev/null 2>&1 || true
  fi
  set +e; DOCKER="sudo docker" check_buildx || exit 2; set -e
  sudo usermod -aG docker "$USER"
  command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH=$HOME/.local/bin:$PATH
  uv tool install "harbor==$HARBOR_VERSION" --with websockets
  [ -d "$PLE_DIR/.git" ] || git clone -q "$KIT_URL" "$PLE_DIR"
  git -C "$PLE_DIR" fetch -q origin "$KIT_COMMIT" || true
  git -C "$PLE_DIR" checkout -q "$KIT_COMMIT"
  # linger keeps the user's systemd manager (and the run unit) alive without a login; restart it so it has the
  # docker group added above
  sudo loginctl enable-linger "$USER"
  sudo systemctl restart "user@$(id -u).service"
  set +e
  echo "SETUP-OK kit $(git -C "$PLE_DIR" rev-parse HEAD), harbor $HARBOR_VERSION, $(sudo docker buildx version | head -1), linger on"
}

do_load() {
  check_vm_project
  local src="gs://$BUCKET/$IMAGES.tar.zst" list="gs://$BUCKET/$IMAGES.txt" n=0 gone=0 tag
  df -h / | tail -1
  echo "LOAD-START $(date -u +%FT%TZ) $src"
  gcloud storage cat "$src" | zstd -d -T0 -q | docker load | tail -3 || die "docker load failed (bucket read access? see grant)"
  gcloud storage cat "$list" > /tmp/images.txt || die "cannot read $list"
  while read -r tag; do
    [ -n "$tag" ] || continue
    n=$((n + 1))
    docker image inspect "$tag" >/dev/null 2>&1 || { gone=$((gone + 1)); echo "not loaded: $tag"; }
  done < /tmp/images.txt
  echo "LOAD-DONE $(date -u +%FT%TZ): $((n - gone)) of $n images present"
  df -h / | tail -1
}

# Build every selected task image that is not in Docker yet, timing each; stop when an image outside
# EXPECTED_MISSING is missing (a changed dataset commit changes every tag and would mean hours of rebuilds).
build_missing() {
  local log="$HOME/build-$RUN_NAME.log"
  sed -i "s/^LOCAL_BUILD_SEC = .*/LOCAL_BUILD_SEC = $LOCAL_BUILD_SEC/" "$PLE_DIR/eval/run.py"
  grep -n '^LOCAL_BUILD_SEC' "$PLE_DIR/eval/run.py"
  (cd "$PLE_DIR" && TASKS="$TASKS" EXPECTED_MISSING="$EXPECTED_MISSING" BUILD_JOBS="$BUILD_JOBS" LOCAL_BUILD_SEC="$LOCAL_BUILD_SEC" \
    uv run python - <<'EOF' 2>&1 | tee -a "$log"
import concurrent.futures, os, subprocess, sys, time
sys.path.insert(0, "eval")
import run  # eval/run.py of the pinned kit
run.LOCAL_BUILD_SEC = int(os.environ["LOCAL_BUILD_SEC"])
dev = run.artifacts.load_dev_set(run.artifacts.DEV_SET_FILE)
ids = run.select_tasks(os.environ.get("TASKS") or None, dev)
found = run.resolve_tasks(ids, None, dict(os.environ))
missing = []
for t in ids:
    # only tasks whose verifier starts from the task image need one (eval/run.py: metadata verifier_image == "task")
    if (run.task_toml(found[t]).get("metadata") or {}).get("verifier_image") != "task":
        continue
    tag = f"plebench-task-{t}:{run.tree_sha256(found[t] / 'environment')[:20]}"
    if subprocess.run(["docker", "image", "inspect", tag], capture_output=True).returncode:
        missing.append(t)
need = [t for t in ids if (run.task_toml(found[t]).get("metadata") or {}).get("verifier_image") == "task"]
print(f"task images: {len(need) - len(missing)} of {len(need)} needed present ({len(ids)} tasks); missing: {', '.join(missing) or 'none'}", flush=True)
unexpected = [t for t in missing if t not in os.environ.get("EXPECTED_MISSING", "").split(",")]
if unexpected:
    print(f"BUILD-STOP: unexpected missing images {', '.join(unexpected)} (dataset commit changed?)", flush=True)
    sys.exit(3)
def build(t):
    t0 = time.time()
    try:
        run.task_image(found[t])
        print(f"BUILT {t} {time.time() - t0:.0f} s", flush=True)
        return 0
    except run.ImageNotBuilt as exc:
        print(f"NOT-BUILT {t} {time.time() - t0:.0f} s: {exc}", flush=True)
        return 1
with concurrent.futures.ThreadPoolExecutor(int(os.environ["BUILD_JOBS"])) as pool:
    failed = sum(pool.map(build, missing))
sys.exit(4 if failed else 0)
EOF
  )
}

set_env() {  # set_env NAME VALUE in the VM copy of submission.yaml
  local f="$HARNESS_DIR/submission.yaml"
  if grep -q "^  $1:" "$f"; then sed -i "s/^  $1: .*/  $1: \"$2\"/" "$f"
  else sed -i "s/^env:\$/env:\n  $1: \"$2\"/" "$f"; fi
}

prepare_harness() {
  local f="$HARNESS_DIR/submission.yaml" kv
  [ -f "$f" ] || die "no $f (run push first)"
  if [ "$MODE" = gemini-full ]; then
    grep -q "^model_api: $GEMINI_MODEL\$" "$f" || die "gemini-full needs model_api $GEMINI_MODEL in the committed file"
    [ -z "$(git -C "$HARNESS_DIR" status --porcelain)" ] || die "gemini-full exports: the harness copy must be clean"
  else
    sed -i "s|^model_api: .*|model_api: $MODEL_API|" "$f"
    for kv in "${SETTINGS[@]}"; do set_env "${kv%%=*}" "${kv#*=}"; done
  fi
  grep -nE '^model_api:|^  [A-Z_]+:' "$f"
}

do_run() {
  print_plan
  check_vm_project
  export PATH=$HOME/.local/bin:$PATH
  do_preflight
  [ "$(git -C "$PLE_DIR" rev-parse HEAD)" = "$KIT_COMMIT" ] || die "kit is not at $KIT_COMMIT (run setup)"
  [ -f "$ENV_FILE" ] || die "no $ENV_FILE: write it by hand on the VM (runbook, shared setup)"
  docker info >/dev/null 2>&1 || die "docker is not usable here: sudo systemctl restart user@\$(id -u).service, then launch"
  sudo shutdown -h "+$HARD_STOP_MIN" "ple $RUN_NAME hard stop" 2>/dev/null
  set -a; # shellcheck disable=SC1090
  . "$ENV_FILE"; set +a
  : "${MODEL_PROXY_URL:?local.env needs MODEL_PROXY_URL}" "${MODEL_PROXY_KEY:?local.env needs MODEL_PROXY_KEY}"
  echo "judge model: ${JUDGE_MODEL:-default (claude-opus-5-5)}"
  export VERTEXAI_PROJECT=$PROJECT
  prepare_harness
  if ! curl -s localhost:4000/health/liveliness >/dev/null; then
    nohup "$PLE_DIR/kit/model_proxy/start.sh" >> "$HOME/proxy-$RUN_NAME.log" 2>&1 < /dev/null &
    for _ in $(seq 1 60); do curl -s localhost:4000/health/liveliness >/dev/null && break; sleep 5; done
  fi
  curl -s localhost:4000/health/liveliness >/dev/null || { echo "RUN-FAIL proxy did not start"; finish 1; }
  echo "BUILD-START $(date -u +%FT%TZ)"
  build_missing || { echo "RUN-FAIL image check or build ($?)"; finish 1; }
  echo "BUILD-DONE $(date -u +%FT%TZ)"
  cd "$PLE_DIR" || finish 1
  uv run python -m kit check "$HARNESS_DIR" --env-file "$ENV_FILE" 2>&1 | tail -12
  local cmd=(uv run python eval/run.py "$HARNESS_DIR" --env-file "$ENV_FILE" --out "runs/$RUN_NAME" --trials "$TRIALS")
  [ "$EXPORT" = 1 ] || cmd+=(--no-export)
  [ -n "$TASKS" ] && cmd+=(--tasks "$TASKS")
  echo "RUN-START $(date -u +%FT%TZ): ${cmd[*]}"
  "${cmd[@]}"
  local rc=$?
  echo "RUN-DONE $(date -u +%FT%TZ) exit $rc"
  # a task that failed in seconds is usually a refused model call (S23: 403 spend cap), so say so next to RUN-DONE
  local refused=0
  python3 "$RUNGUARD" refusals "$HOME/proxy-$RUN_NAME.log" "runs/$RUN_NAME" || refused=1
  if [ "$PILOT" = 1 ]; then
    if [ "$rc" = 0 ] && [ "$refused" = 0 ]; then
      python3 "$RUNGUARD" pilot-mark --marker "$HOME/pilot-$MODE.json" --mode "$MODE" --run-name "$RUN_NAME" \
        --harness "$(git -C "$HARNESS_DIR" rev-parse HEAD 2>/dev/null)"
    else
      echo "WARN pilot not marked (exit $rc, refused calls $refused): the full run of --mode $MODE stays blocked"
    fi
  fi
  finish "$rc"
}

finish() {
  if [ "$POWER_OFF" = 1 ]; then sudo shutdown -h +3 "ple $RUN_NAME ended"; else sudo shutdown -c 2>/dev/null; fi
  exit "$1"
}

case "$ACTION" in
  plan) print_plan ;;
  create) do_create ;;
  grant) do_grant ;;
  revoke) do_revoke ;;
  push) do_push ;;
  vm-setup) do_vm_setup ;;
  vm-load) do_vm_load ;;
  launch) do_launch ;;
  status) do_status ;;
  fetch) do_fetch ;;
  stop) gcloud compute instances stop "$VM" "${G[@]}" --quiet; vm_status ;;
  delete) gcloud compute instances delete "$VM" "${G[@]}" --quiet ;;
  setup) do_setup ;;
  load) do_load ;;
  preflight) do_preflight ;;
  run) do_run ;;
  *) die "unknown action: $ACTION (see --help)" ;;
esac

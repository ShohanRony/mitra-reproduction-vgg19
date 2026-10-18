#!/bin/bash
# Self-running recovery-control rerun: seeds 1,2,3, one after another, with
# resume-on-crash and no agent/human needed while it runs.
set -uo pipefail

# --- Re-launch under systemd-inhibit so sleep/idle/lid-close can't kill a 15h run ---
if [ -z "${_RC_INHIBITED:-}" ]; then
  export _RC_INHIBITED=1
  if command -v systemd-inhibit >/dev/null 2>&1; then
    exec systemd-inhibit --what=sleep:idle:handle-lid-switch --why="recovery-control training" "$0" "$@"
  else
    echo "WARNING: systemd-inhibit not found; the system may sleep during this run." >&2
  fi
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"
PY=/home/shohan/research/mitra-reproduction/.venv/bin/python
LOG="results_rerun/train.log"
RESUME_LOG="results_rerun/resume_log.csv"
MIN_FREE_KB=$((2 * 1024 * 1024))  # 2GB
MAX_RETRIES=3
CLEAN_UPSTREAM=/home/shohan/green-ai-research/publish/_external_clean/rethinking-network-pruning

clean_upstream_pycache() {
  # Our own clone, our own import side-effect -- never the forbidden original.
  # Must run before every single invocation, not just once per seed: the
  # previous invocation's own import dirties it again on exit, so a resumed
  # or retried run would otherwise always fail run_experiment.py's own
  # "unmodified upstream checkout" check.
  find "$CLEAN_UPSTREAM" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null
  true
}

log() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOG"; }

check_mounted_and_writable() {
  local target
  target=$(readlink -f "$REPO_DIR/results_rerun" 2>/dev/null)
  if [ -z "$target" ] || [ ! -d "$target" ]; then
    log "ERROR: results_rerun does not resolve to an existing directory (drive not mounted?)."
    log "ACTION NEEDED: remount the drive, then rerun this script: $0"
    exit 1
  fi
  if ! touch "$target/.write_test" 2>/dev/null; then
    log "ERROR: results_rerun resolves to $target but is not writable."
    log "ACTION NEEDED: remount the drive (rw), then rerun this script: $0"
    exit 1
  fi
  rm -f "$target/.write_test"
}

check_free_space() {
  local target free_kb
  target=$(readlink -f "$REPO_DIR/results_rerun")
  free_kb=$(df --output=avail "$target" | tail -1 | tr -d ' ')
  log "free space on $target: ${free_kb}KB"
  if [ "$free_kb" -lt "$MIN_FREE_KB" ]; then
    log "ERROR: free space below 2GB. Stopping. Nothing was deleted."
    exit 1
  fi
}

wait_for_other_run_experiment() {
  local pid
  pid=$(pgrep -f "run_experiment.py" | head -1)
  if [ -n "$pid" ]; then
    log "run_experiment.py already running (PID $pid) -- waiting for it to exit, not starting a second one."
    while kill -0 "$pid" 2>/dev/null; do sleep 10; done
    log "PID $pid has exited."
  fi
}

seed_is_completed() {
  local out="$1"
  [ -f "$out/results.json" ] || return 1
  "$PY" - "$out/manifest.json" <<'PYEOF' 2>/dev/null
import json, sys
m = json.load(open(sys.argv[1]))
sys.exit(0 if m.get("status", "").startswith("completed") else 1)
PYEOF
}

last_epoch_file() {
  local out="$1"
  ls -t "$out/epochs/"*.json 2>/dev/null | head -1
}

log_crash() {
  local seed="$1" code="$2" out="$3"
  local last_epoch
  last_epoch=$(last_epoch_file "$out")
  if [ ! -f "$RESUME_LOG" ]; then
    echo "utc,seed,exit_code,last_epoch_file" > "$RESUME_LOG"
  fi
  echo "$(date -u +%FT%TZ),$seed,$code,${last_epoch:-none}" >> "$RESUME_LOG"
}

mkdir -p results_rerun
touch "$LOG"

for seed in 1 2 3; do
  OUT="results_rerun/seed${seed}"
  check_mounted_and_writable
  check_free_space

  if seed_is_completed "$OUT"; then
    log "seed $seed already completed -- skipping."
    continue
  fi

  wait_for_other_run_experiment

  if seed_is_completed "$OUT"; then
    log "seed $seed completed while we were waiting for the other process -- skipping, not resuming a finished run."
    continue
  fi

  attempt=0
  while true; do
    clean_upstream_pycache
    args=(run_experiment.py
      --upstream external/rethinking-network-pruning
      --upstream-revision 2ac473d70a09810df888e932bb394f225f9ed2d1
      --device cuda --seed "$seed" --out "$OUT"
      --data data --cifar-c data/CIFAR-10-C --recovery-control)
    if [ -d "$OUT" ]; then
      args+=(--resume)
    fi
    log "starting seed $seed (attempt $((attempt + 1))): ${args[*]}"
    "$PY" "${args[@]}" >> "$LOG" 2>&1
    status=$?
    log "seed $seed attempt $((attempt + 1)) exited with code $status"
    if [ "$status" -eq 0 ]; then
      break
    fi
    log_crash "$seed" "$status" "$OUT"
    attempt=$((attempt + 1))
    if [ "$attempt" -ge "$MAX_RETRIES" ]; then
      log "ERROR: seed $seed failed $MAX_RETRIES times. Stopping. See $RESUME_LOG and $LOG."
      exit 1
    fi
    log "retrying seed $seed with --resume in 60s (attempt $((attempt + 1)) of $MAX_RETRIES)"
    sleep 60
  done
done

log "all 3 seeds complete -- running analysis"
"$PY" scripts/analyze_recovery_control.py >> "$LOG" 2>&1
analysis_status=$?
if [ "$analysis_status" -ne 0 ]; then
  log "ERROR: analysis script failed with code $analysis_status. See $LOG."
  exit 1
fi

echo "ALL DONE"
echo "Report: $REPO_DIR/results/recovery_control_report.md"

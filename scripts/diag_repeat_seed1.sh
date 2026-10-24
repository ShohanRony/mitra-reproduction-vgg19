#!/bin/bash
# Diagnostic only -- not part of the main analysis (see docs/deviations.md item 9).
# Runs repeatA then repeatB: seed 1, --resume, no --recovery-control, no --cifar-c,
# so the baseline loop is a no-op and pruned30_recovered (pruning + 40 recovery
# epochs) runs fresh each time, staged from the true original seed1 checkpoint.
set -uo pipefail

if [ -z "${_DIAG_INHIBITED:-}" ]; then
  export _DIAG_INHIBITED=1
  if command -v systemd-inhibit >/dev/null 2>&1; then
    exec systemd-inhibit --what=sleep:shutdown --why="diag repeats" "$0" "$@"
  else
    echo "WARNING: systemd-inhibit not found; the system may sleep during this run." >&2
  fi
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"
PY=/home/shohan/research/mitra-reproduction/.venv/bin/python
DRIVE=/media/shohan/76A0A683A0A64987/mitra_diag_repeats
LOG="$DRIVE/diag_repeat.log"
CLEAN_UPSTREAM=/home/shohan/green-ai-research/publish/_external_clean/rethinking-network-pruning

log() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOG"; }

clean_upstream_pycache() {
  # Same reason as scripts/run_recovery_control.sh: our own import side-effect
  # dirties the checkout and must be cleared before every invocation.
  find "$CLEAN_UPSTREAM" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null
  true
}

check_mounted() {
  if ! findmnt /media/shohan/76A0A683A0A64987 >/dev/null 2>&1; then
    log "ERROR: external drive not mounted at /media/shohan/76A0A683A0A64987. Stopping."
    exit 1
  fi
}

run_repeat() {
  local out="$1"
  check_mounted
  clean_upstream_pycache
  log "starting $out"
  "$PY" run_experiment.py \
    --upstream external/rethinking-network-pruning \
    --upstream-revision 2ac473d70a09810df888e932bb394f225f9ed2d1 \
    --device cuda --seed 1 --out "$out" \
    --data data --resume >> "$LOG" 2>&1
  local status=$?
  log "$out exited with code $status"
  return $status
}

mkdir -p "$DRIVE"
touch "$LOG"
check_mounted

run_repeat "$DRIVE/repeatA" || { log "repeatA failed -- stopping before repeatB"; exit 1; }
run_repeat "$DRIVE/repeatB" || { log "repeatB failed"; exit 1; }

log "both repeats finished -- running comparison"
"$PY" scripts/compare_diag_repeat.py >> "$LOG" 2>&1
cmp_status=$?
if [ "$cmp_status" -ne 0 ]; then
  log "ERROR: comparison script failed with code $cmp_status."
  exit 1
fi

log "committing report on recovery-control branch (scripts were already committed before launch)"
git add results/diag_repeat_seed1.md docs/deviations.md
git commit -m "Diagnostic: pruned30_recovered repeat report for seed 1 (not part of main analysis)"

echo "ALL DONE"

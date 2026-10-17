#!/bin/bash
# Quick status snapshot of the recovery-control rerun. No agent involved.
set -uo pipefail
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

echo "=== running process ==="
pid=$(pgrep -f "run_experiment.py" | head -1)
if [ -n "$pid" ]; then
  cmd=$(ps -o args= -p "$pid")
  seed=$(echo "$cmd" | grep -oP '(?<=--seed )\S+')
  echo "PID $pid running, seed $seed"
else
  echo "no run_experiment.py process is currently running"
fi

echo
echo "=== current phase / latest epoch ==="
newest_epoch_file=""
newest_mtime=0
for f in results_rerun/seed*/epochs/*.json; do
  [ -e "$f" ] || continue
  mtime=$(stat -c %Y "$f")
  if [ "$mtime" -gt "$newest_mtime" ]; then
    newest_mtime=$mtime
    newest_epoch_file=$f
  fi
done
if [ -n "$newest_epoch_file" ]; then
  echo "newest epoch file: $newest_epoch_file"
  cat "$newest_epoch_file"
  echo
  echo "(phase/epoch/seconds above; corruption evaluation runs after the last recovery"
  echo " epoch and does not write epoch files, so no new epoch file for a while can mean"
  echo " clean+corruption evaluation is in progress instead of a crash)"
else
  echo "no epoch files found yet"
fi

echo
echo "=== rough time remaining ==="
if [ -n "$newest_epoch_file" ]; then
  python3 - "$newest_epoch_file" <<'PYEOF'
import json, sys
d = json.load(open(sys.argv[1]))
phase, epoch, secs = d["phase"], d["epoch"], d["seconds"]
total = 160 if phase == "baseline" else 40
remaining_this_phase = max(total - epoch, 0)
print(f"phase={phase} epoch={epoch}/{total}, ~{secs:.1f}s/epoch -> "
      f"~{remaining_this_phase * secs / 60:.1f} min left in this phase "
      f"(does not include remaining phases or corruption eval)")
PYEOF
fi

echo
echo "=== last 5 lines of train.log ==="
tail -5 results_rerun/train.log 2>/dev/null || echo "no train.log yet"

echo
echo "=== disk space ==="
df -h / 2>/dev/null | tail -1 | awk '{print "root (/): " $4 " free of " $2}'
target=$(readlink -f results_rerun 2>/dev/null)
if [ -n "$target" ]; then
  df -h "$target" 2>/dev/null | tail -1 | awk -v t="$target" '{print t ": " $4 " free of " $2}'
else
  echo "results_rerun: drive not mounted"
fi

echo
echo "=== GPU ==="
nvidia-smi --query-gpu=utilization.gpu,temperature.gpu,power.draw --format=csv 2>/dev/null || echo "nvidia-smi not available"

echo
echo "=== resume_log.csv ==="
if [ -f results_rerun/resume_log.csv ]; then
  cat results_rerun/resume_log.csv
else
  echo "(no crashes logged)"
fi

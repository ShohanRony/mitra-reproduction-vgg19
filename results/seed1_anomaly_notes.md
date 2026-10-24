# Seed 1 anomaly notes (read-only investigation)

No training was run for this investigation. No file in `results/`, `results_rerun/`, or
the original project at `/home/shohan/research/mitra-reproduction/` was modified.

## 1. Item 6, quoted verbatim, and which of my two reports was right

`docs/deviations.md`, item 6, in full:

> ## 6. Recovery-control rerun used a fresh upstream clone, not the original checkout
>
> The `recovery-control` rerun (`results_rerun/seed{1,2,3}/`) points `external/rethinking-network-pruning`
> at a fresh clone of the upstream repository, checked out to the same pinned commit
> (`2ac473d70a09810df888e932bb394f225f9ed2d1`), rather than the original checkout used for
> `results/seed{1,2,3}/`. The original checkout has untracked `__pycache__/` folders left
> over from prior runs, which fails `run_experiment.py`'s own "unmodified upstream checkout"
> dirty-check — and that checkout lives outside this repository's working area, where it must
> not be modified. The fresh clone is byte-identical at the Python-source level (same pinned
> commit, same files); only filesystem-level build artifacts differ, and those are excluded
> from the fresh clone's provenance entirely since it was never run before being pinned.
> `run_experiment.py` and `src/metrics.py` hashes for both the fresh-clone rerun and the
> original working copy that produced `results/seed1-3` are recorded in
> `provenance/rerun_code_hashes.txt` and are identical.

Item 9 (the one I added for the previous diagnostic) quotes/uses item 6 correctly: it cites
item 6 only to explain why staging from `results_rerun/seed1`'s manifest required
`--recovery-control` to pass the resume guard (a `configuration.recovery_control` mismatch,
unrelated to the upstream clone), and explicitly treats item 6 as a separate matter
("independent of the separate recovery-control rerun already covered in item 6 above").

**My final chat summary in the previous turn was wrong.** It said the observed
`pruned30_recovered` train-loss divergence between `results_rerun/seed1` and
original/repeatA/repeatB was explained by "the fresh upstream clone... documented in item 6."
That cannot be right: item 6 itself states the fresh clone is **byte-identical at the
Python-source level** to the original checkout — only filesystem build artifacts
(`__pycache__/`) differ. A byte-identical source tree cannot produce a numeric training
divergence. I misapplied item 6 to explain something it explicitly rules out as its own
cause. The real cause of that divergence is still open — see section 4 below for what this
investigation actually found (and did not find).

## 2. Which path did the repeats use

**Path A** — staged from the original seed 1 manifest (`recovery_control: false`), run
without `--recovery-control`. The resume guard accepted it. No fallback to Path B was
needed. (This is unchanged from the prior diagnostic; restated here for the record since
this report stands on its own.)

## 3. Manifest comparison table

Fields not present in `manifest.json` (upstream path, dirty flag, full command line,
environment variables) are filled from `results_rerun/train.log`, `results_rerun/seed1/failure.json`,
and direct filesystem checks, with the source noted. Where a field was not recoverable at
all, it says so rather than guessing.

| field | original seed1 | rerun seed1 | rerun seed2 | rerun seed3 | repeatA |
|---|---|---|---|---|---|
| upstream path (arg) | not logged; inferred `external/rethinking-network-pruning` under `/home/shohan/research/mitra-reproduction/` | `external/rethinking-network-pruning` (train.log) | `external/rethinking-network-pruning` (train.log) | `external/rethinking-network-pruning` (train.log) | `external/rethinking-network-pruning` (this invocation) |
| upstream folder is a symlink? | **no** — real directory (`drwxrwxr-x ... rethinking-network-pruning`) | yes → `_external_clean/rethinking-network-pruning` | yes → `_external_clean/rethinking-network-pruning` | yes → `_external_clean/rethinking-network-pruning` | yes → `_external_clean/rethinking-network-pruning` (same symlink) |
| upstream revision | `2ac473d70a09810df888e932bb394f225f9ed2d1` | `2ac473d70a09810df888e932bb394f225f9ed2d1` | `2ac473d70a09810df888e932bb394f225f9ed2d1` | `2ac473d70a09810df888e932bb394f225f9ed2d1` | `2ac473d70a09810df888e932bb394f225f9ed2d1` |
| upstream dirty flag | not recorded (checked live only; this run succeeded, so it was clean at check time) | not recorded for the *successful* run; the **final recorded failure** (22:32:18Z) was dirty — see section 4 | not recorded (succeeded; no failure.json present) | not recorded (succeeded; no failure.json present) | not recorded (succeeded; checked live only) |
| full command line | not logged anywhere found | `run_experiment.py --upstream external/rethinking-network-pruning --upstream-revision 2ac473d70a09810df888e932bb394f225f9ed2d1 --device cuda --seed 1 --out results_rerun/seed1 --data data --cifar-c data/CIFAR-10-C --recovery-control --resume` (train.log + failure.json `command`) | `run_experiment.py --upstream external/rethinking-network-pruning --upstream-revision 2ac473d70a09810df888e932bb394f225f9ed2d1 --device cuda --seed 2 --out results_rerun/seed2 --data data --cifar-c data/CIFAR-10-C --recovery-control [--resume on 2nd attempt]` (train.log) | `run_experiment.py --upstream external/rethinking-network-pruning --upstream-revision 2ac473d70a09810df888e932bb394f225f9ed2d1 --device cuda --seed 3 --out results_rerun/seed3 --data data --cifar-c data/CIFAR-10-C --recovery-control` (train.log) | `run_experiment.py --upstream external/rethinking-network-pruning --upstream-revision 2ac473d70a09810df888e932bb394f225f9ed2d1 --device cuda --seed 1 --out <repeatA> --data data --resume` (this invocation, no `--recovery-control`, no `--cifar-c`) |
| start (`utc`) | 2026-09-20T13:40:57Z | 2026-10-17T17:36:36Z (manifest) / 2026-10-17T17:36:34Z (train.log, the actual first launch) | 2026-10-18T19:22:21Z (manifest) | 2026-10-18T23:25:27Z (manifest) | 2026-10-24T09:01:55Z |
| end (`completed_utc`) | 2026-09-20T13:57:11Z | 2026-10-17T22:30:08Z | 2026-10-18T23:25:24Z | 2026-10-19T04:13:34Z | 2026-10-24T09:47:53Z |
| `gpu_peak_allocated_bytes` | 1341356032 | 1374779392 | 1374779392 | 1374779392 | 1341356032 |
| recorded environment variables | none recorded in any manifest for any run — `manifest.json` has no env field. The code sets `CUBLAS_WORKSPACE_CONFIG=:4096:8` via `os.environ.setdefault(...)` internally if unset, but the actual inherited shell environment at invocation time is not captured anywhere for any of these five runs. | (same — none recorded) | (same) | (same) | (same) |

**Fields where rerun seed1 differs from *both* rerun seed2 and rerun seed3:**

- **`gpu_peak_allocated_bytes` does not differ** — all three reruns recorded exactly `1374779392`. No anomaly here.
- **Upstream path, symlink status, revision, and the base command line template do not differ** between rerun seed1/2/3 — all three used the identical symlinked `external/rethinking-network-pruning` at the same pinned revision with the same flags (`--cifar-c data/CIFAR-10-C --recovery-control`).
- **The one real difference is operational, not configurational**: rerun seed1 is the only one of the three with a `failure.json` on disk and 3 logged rows in `resume_log.csv` — seed2 has 1 logged row (an external power-off, not a Python exception, so no `failure.json`), seed3 has zero. This is a difference in *what happened after each seed's training finished* (see section 4), not in any manifest field, upstream state, or GPU memory figure.
- Start/end timestamps necessarily differ for all three (sequential runs) and aren't a meaningful "anomaly" by themselves.

## 4. Did seed 1's pruned phase run in the same process as its baseline phase, as for seeds 2 and 3?

**Yes, as far as the available logs show** — with one important caveat about *why* this
needed checking at all.

- `results_rerun/resume_log.csv` has exactly 3 rows for seed 1, all timestamped
  **22:30:15Z, 22:31:16Z, 22:32:18Z on 2026-10-17** — all *after* the manifest's own
  `completed_utc` of **22:30:08Z**. In other words, by the time any crash was logged,
  seed 1's manifest already said `status: completed_reconstruction_clean_and_corruption`.
  No crash is logged *before* that completion, so nothing interrupted baseline or
  `pruned30_recovered` training itself for seed 1 — they ran inside the single continuous
  process that started at `17:36:34Z` (per `train.log`'s first "starting seed 1" line) and
  finished at `22:30:08Z`.
- `results_rerun/seed1/failure.json` (the one retained failure record — this path gets
  overwritten on each new failure, so only the last of the 3 survives) confirms what those
  3 crashes actually were: `RuntimeError: "Use an unmodified upstream checkout to preserve
  provenance"`, raised at `run_experiment.py:75` — the **dirty-upstream-checkout guard**,
  which runs *before* the model is built and *before* the manifest/resume guard. None of
  the 3 recorded failures reached training code at all.
- The exact root cause is already documented in this repo's own git history, independent of
  this investigation: commit `c11c786` ("Fix recovery-control orchestration bug that wasted
  seed 1's 3 retries", 2026-10-18 10:45:30 +0600) explains it directly — the orchestrator
  script (`scripts/run_recovery_control.sh`) checked whether seed 1 was already complete
  *once*, before waiting for an already-running `run_experiment.py` process, but not again
  *after* waiting. Seed 1 finished successfully while the script was still waiting on it, so
  the script then pointlessly tried to "resume" an already-finished run — which, on
  importing the upstream `models` package, re-dirtied the upstream clone with a fresh
  `__pycache__/`, causing the guard to reject exactly that pointless resume attempt 3 times
  (60s apart, matching the retry back-off) before the script gave up. The commit message
  states directly: "Seed 1's actual results ... were never touched by the failed retries;
  they failed before reaching training. No data lost."
- Seed 2 and seed 3, by contrast: seed 3 ran with zero logged crashes, one continuous
  process start-to-finish. Seed 2 had one real interruption *during baseline* (clean
  `systemd-poweroff`, documented in deviations item 8a) — but the resumed process, once
  started, ran continuously through to completion with no further logged crash, so its
  baseline(-remainder) and `pruned30_recovered` phases also shared one continuous process.

**Conclusion: seed 1's `pruned30_recovered` phase ran in the same process as its baseline
phase**, matching seeds 2 and 3. The 3 logged failures are real, but they are a
post-completion orchestration artifact that never touched training, and they do **not**
explain the `pruned30_recovered`-epoch-1 train-loss divergence between `results_rerun/seed1`
and original/repeatA/repeatB found in the prior diagnostic (`results/diag_repeat_seed1.md`).
That divergence remains unexplained by anything found in this investigation.

## 5. GPU/process contention around the start of seed 1's rerun pruned phase

Pinned the time window from epoch-file mtimes: `results_rerun/seed1/epochs/baseline_160.json`
was written at `2026-10-17 20:37:12Z`; `pruned30_recovered_001.json` at `2026-10-17 20:46:07Z`
(the ~9-minute gap between them is baseline's own clean+corruption evaluation, 1 clean set +
15 corruption types × 5 severities, not a stall). Checked `journalctl` for the boot covering
this window (boot `-5`, `2026-10-17 21:47:50 +0600` to `2026-10-18 11:37:43 +0600`, which
covers `20:30–20:55 UTC` on 2026-10-17):

- No `nvidia`, `cuda`, `gpu`, `oom`, `out of memory`, or `kill` matches in the journal for
  `2026-10-18 02:30:00` to `02:55:00` local time (`20:30`–`20:55 UTC`), the window
  surrounding baseline's end and the pruned phase's start.
- No other Python or `run_experiment.py` process is logged starting anywhere in this boot
  besides the training run itself and the (later, unrelated) `blueman-applet` dbus activation.
- Kernel ring buffer for this boot shows only the NVIDIA driver's normal load-at-boot
  messages from `21:47:51–52` (over 40 minutes before the window in question) — nothing
  at or near the pruned-phase transition.
- The only AppArmor denial in this boot (`23:55:45`, `gemini-desktop` snap denied reading
  another process's `/proc/.../oom_score_adj`) is over 3 hours after the window and unrelated
  to GPU/CUDA.

**No evidence of another process competing for the GPU or using large amounts of memory**
around the start of seed 1's rerun pruned phase. This does not explain the observed
divergence either — it rules out the most obvious external-interference explanation, leaving
the cause still open.

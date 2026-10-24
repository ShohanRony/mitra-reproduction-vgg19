# Deviations, gaps, and honest provenance limitations

## 1. No cryptographic proof that seed1-3 results were produced with the fixed `run_experiment.py`

`run_experiment.py` had a bug: `importlib.import_module("models")` resolved
to the upstream repo's empty top-level `models` package instead of
`models.cifar`, so `vgg19_bn` was never found (fixed in the commit
"Fix models import to models.cifar in run_experiment.py"). No run manifest or
log records the SHA-256 of `run_experiment.py` itself at run time — only the
upstream *model source* files are hashed (see `upstream.model_source_sha256`
in each `results/seed*/manifest.json`), not the harness script that imports
them.

What supports (but does not cryptographically prove) that seed1-3 used the
fixed code:
- `results/laptop-preflight/preflight.json` (a real forward/backward pass,
  `status: "passed_forward_backward_only"`) could only have succeeded if the
  import bug was already fixed, since `vgg19_bn` must resolve to build the
  model.
- File timestamps in `provenance/file_timestamps.csv` show the preflight
  (2026-09-20 14:17 +0600) predates `results/seed1/results.json`
  (2026-09-20 19:57 +0600).
- The only diff between the two originally-committed `run_experiment.py`
  versions and the version added in this repo's third commit is the single
  one-line import fix (verified with `git diff` at package time).

This is circumstantial, not a hash match. If exact run-time source identity
matters, it cannot be established retroactively — stated plainly here rather
than papered over.

## 2. No matched-training dense control (200-epoch baseline)

See `docs/protocol.md` — the pruned arm gets 40 more epochs of training than
the baseline arm, and that confound is not controlled for in this
reconstruction. Planned as future work.

## 3. Unresolved ambiguities inherited from the paper text

`docs/assumptions.md` lists every point where the paper's text underspecified
the protocol (ECE estimator conflict between the stated equation and the
experimental section, LR boundary indexing, checkpoint selection, etc.) and
states the explicit decision made here. None of these were resolved by
consulting author code, because no author-released code for this experiment
was found (`docs/sources.md`).

## 4. Commit history predates the successful training runs

This repository's git history begins with 2 commits from 2026-09-20, both
from an earlier attempt that was blocked by a missing GPU/CUDA environment
(see `REPORT.md` and `docs/resumed_status.md` for that attempt's honest
"no numerical result" status). The actual successful seed1/2/3 training runs
happened later the same day on different hardware and were originally
uncommitted working-tree files. This repository adds them in a dedicated
commit; `provenance/file_timestamps.csv` records each result file's
*original* filesystem modification time (September 2026) so the commit date
is not mistaken for the measurement date.

## 5. Matched-training control (arm b) and classwise ECE added post hoc

Arm (b) — unpruned model trained for the same total 200 epochs (160 + 40 at LR 0.001) as
the pruned-and-recovered model — was not part of the original §2.3 reconstruction (see
item 2 above). It was added later, in the `recovery-control` branch, specifically to test
whether the clean-ECE gap reported in §2.3/`results/cross_seed_report.md` is attributable
to pruning or to the extra 40 epochs of training alone.

Classwise ECE (one-vs-rest, equal-mass, 10 bins, mean over 10 classes) was also not
computed in the original reconstruction, which only reported aggregate top-label ECE. It
was added in the same `recovery-control` branch, computed from the already-saved
per-example predictions (`scripts/classwise_ece.py`), without retraining.

Both additions are logged here because they change what can be concluded from the
existing seed1-3 data after the fact — the original runs were not designed with either
in mind. See `docs/recovery_control_plan.md` for the analysis plan and
`results/recovery_control_report.md` for the outcome.

## 6. Recovery-control rerun used a fresh upstream clone, not the original checkout

The `recovery-control` rerun (`results_rerun/seed{1,2,3}/`) points `external/rethinking-network-pruning`
at a fresh clone of the upstream repository, checked out to the same pinned commit
(`2ac473d70a09810df888e932bb394f225f9ed2d1`), rather than the original checkout used for
`results/seed{1,2,3}/`. The original checkout has untracked `__pycache__/` folders left
over from prior runs, which fails `run_experiment.py`'s own "unmodified upstream checkout"
dirty-check — and that checkout lives outside this repository's working area, where it must
not be modified. The fresh clone is byte-identical at the Python-source level (same pinned
commit, same files); only filesystem-level build artifacts differ, and those are excluded
from the fresh clone's provenance entirely since it was never run before being pinned.
`run_experiment.py` and `src/metrics.py` hashes for both the fresh-clone rerun and the
original working copy that produced `results/seed1-3` are recorded in
`provenance/rerun_code_hashes.txt` and are identical.

## 7. Automatic crash/resume logging for the recovery-control rerun

`scripts/run_recovery_control.sh` logs every crash and resume attempt automatically to
`results_rerun/resume_log.csv` (timestamp, seed, exit code, last completed epoch file). This
entry will be updated with a summary of that log's contents once the full 3-seed rerun has
completed. [Placeholder — to be filled in after the run finishes; see
`results_rerun/resume_log.csv` directly for the live record in the meantime.]

## 8a. 2026-10-19: seed 2 interrupted by a clean machine shutdown, resumed

The host machine was powered off (clean `systemd-poweroff`, not a crash, suspend, or
OOM-kill — confirmed via `journalctl -b -1`) while seed 2 was mid-baseline, killing
`run_recovery_control.sh`/`run_experiment.py` outright. On the subsequent boot, the
external drive backing `results_rerun/` (via symlink) was not auto-remounted, so
`results_rerun/` was briefly a dangling symlink; it was manually remounted
(`udisksctl mount -b /dev/nvme0n1p3`) before diagnosis could continue. No files in
`results_rerun/`, `results/seed1-3`, or the training/analysis scripts were modified.
Seed 1 was already complete (all 3 arms) and was skipped on restart. Seed 2 was
resumed via `run_experiment.py ... --resume` from baseline epoch 41/160 (last
checkpointed epoch before the shutdown). No code bug was involved.

## 8. Corruption evaluation report for seed 1 alone is explicitly insufficient

`results/seed1/corruption_eval_report.md` is a single-seed report generated
before seeds 2 and 3 completed; it is retained for provenance but
`results/cross_seed_report.md` explicitly states that single-seed report was
"insufficient" for any directional claim, and is the authoritative summary.

## 9. 2026-10-24: `pruned30_recovered` repeat diagnostic for seed 1 (diagnostic, not part of the main analysis)

Ran `scripts/diag_repeat_seed1.sh`, which stages `checkpoints/baseline_last.pt` and
`manifest.json` for seed 1 twice into `repeatA`/`repeatB` on the external drive
(`/media/shohan/76A0A683A0A64987/mitra_diag_repeats/`) and resumes with
`--seed 1 --resume` (no `--recovery-control`, no `--cifar-c`), so the baseline loop is a
no-op and only `pruned30_recovered` (pruning + 40 recovery epochs) runs fresh each time.
Purpose: check whether the pipeline reproduces its own `pruned30_recovered` numbers
bit-for-bit when restarted from the same checkpoint, independent of the separate
recovery-control rerun already covered in item 6 above.

Staging source: the true original seed 1 run,
`/home/shohan/research/mitra-reproduction/results/seed1/` (checkpoint + manifest),
copied read-only, SHA-256 verified identical to the source before and after copying for
both `repeatA` and `repeatB`. Nothing in that source directory, `results/`, or
`results_rerun/` was modified, moved, or deleted.

Guard check: before launching the real runs, `--preflight-only --resume` was used against
`repeatA`'s staged manifest to test `run_experiment.py`'s resume guard cheaply (one
forward/backward pass, no epoch loop, no checkpoint write) without committing to the full
run. The original's manifest (`recovery_control: false`) was accepted by the guard without
`--recovery-control` — **Path A**, no fallback needed. (For reference: staging from
`results_rerun/seed1`'s manifest instead, which was produced *with*
`--recovery-control`, was tried first and rejected with
`RuntimeError: Cannot resume with different configuration or upstream source`, because its
`configuration.recovery_control` is `true`. That rejected stage was kept, renamed to
`repeatA_rejected_stage`, rather than deleted or reused.)

Result and comparison across original / `results_rerun` / `repeatA` / `repeatB` are in
`results/diag_repeat_seed1.md`. This diagnostic does not change, and is not part of, the
main §2.3 reconstruction or the recovery-control analysis in item 5/6 above.

# Recovery-control analysis plan

Written before any new results exist (before Step 2 or Step 3 of the recovery-control run).

## Arms

- **(a) baseline** — 160 epochs, no pruning. Already exists: `results/seed{1,2,3}/`.
- **(b) unpruned + 40 epochs at LR 0.001** — the matched-training dense control. New:
  `results_rerun/seed{1,2,3}/` (`unpruned_extra40_control` phase, produced by
  `run_experiment.py --recovery-control`).
- **(c) pruned 30% + 40 epochs at LR 0.001** — already exists:
  `results/seed{1,2,3}/` (`pruned30_recovered` phase). Also reproduced in
  `results_rerun/seed{1,2,3}/` as part of the same rerun, for the replication check (Step 4).

## Metrics

- Clean accuracy
- Clean ECE (equal-mass, equal-width)
- Classwise ECE (one-vs-rest, equal-mass, 10 bins, mean over 10 classes — see
  `scripts/classwise_ece.py`)
- Pooled corruption ECE per severity (equal-mass)
- mPC per severity

## Differences reported, per metric and per seed

- (c − a) — pruned vs. baseline (the original §2.3 comparison)
- (b − a) — unpruned+40 vs. baseline (the training-time-only effect)
- (c − b) — pruned+40 vs. unpruned+40 (pruning's effect once training time is matched)

## Interpretation rule (fixed in advance, applies to clean equal-mass ECE and classwise ECE only)

- **"Training time explains it"**: (b − a) > 0 in 3/3 seeds, AND (c − b) has mixed signs
  (not all three seeds the same sign).
- **"Pruning adds an effect"**: (c − b) > 0 in 3/3 seeds.
- **Anything else**: "inconclusive at 3 seeds."

This rule is applied exactly as written in Step 5, without reinterpretation, regardless of
what the resulting numbers turn out to be.

## Scope and status, stated in advance

- Exploratory. 3 seeds. Directional only.
- No p-values, no TOST, anywhere in this analysis.
- Classwise ECE was not part of the original §2.3 reconstruction — it is added here, post
  hoc, specifically for this recovery-control analysis. Logged in `docs/deviations.md`.
- Arm (b) was not part of the original §2.3 reconstruction either — it is added here, post
  hoc, as the matched-training dense control that §2.3/§6/H2 identifies as missing. Also
  logged in `docs/deviations.md`.

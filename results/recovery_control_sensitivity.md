# Sensitivity: interpretation-rule outcome if seed 1's pruned value is the original run, not the rerun

Context: `results_rerun/seed1` does not bit-reproduce the original `results/seed1` for the
`pruned30_recovered` arm (see investigation in this task's chat report). This table asks:
does the recovery-control headline conclusion survive swapping seed 1's rerun `c` value for
its original `results.json` value? Seeds 2 and 3, and seed 1's `a`/`b`, are unchanged
(seeds 2/3 were never run originally, and seed 1's `a`/`b` reproduce exactly -- only
`pruned30_recovered`/`c` differs). Descriptive only, same fixed-in-advance rule as
`docs/recovery_control_plan.md`, applied without reinterpretation.

## Version A: rerun-only (as already reported in recovery_control_report.md)

| Metric | Seed | a | b | c (rerun) | b-a | c-b | Outcome |
|---|---|---|---|---|---|---|---|
| Clean ECE (equal-mass) | 1 | 0.047083 | 0.048210 | 0.048810 | +0.001127 | +0.000600 | |
| Clean ECE (equal-mass) | 2 | 0.046155 | 0.049472 | 0.047353 | +0.003317 | -0.002119 | |
| Clean ECE (equal-mass) | 3 | 0.048462 | 0.048319 | 0.048814 | -0.000143 | +0.000495 | **inconclusive at 3 seeds** |
| Clean classwise ECE | 1 | 0.009279 | 0.009693 | 0.009698 | +0.000414 | +0.0000052 | |
| Clean classwise ECE | 2 | 0.008888 | 0.009624 | 0.009210 | +0.000736 | -0.000414 | |
| Clean classwise ECE | 3 | 0.009390 | 0.009447 | 0.009219 | +0.0000570 | -0.000228 | **"Training time explains it"** |

## Version B: seed 1's c = ORIGINAL pruned30_recovered value (a, b unchanged; seeds 2/3 unchanged)

| Metric | Seed | a | b | c (original) | b-a | c-b | Outcome |
|---|---|---|---|---|---|---|---|
| Clean ECE (equal-mass) | 1 | 0.047083 | 0.048210 | 0.047864 | +0.001127 | **-0.000346** | |
| Clean ECE (equal-mass) | 2 | 0.046155 | 0.049472 | 0.047353 | +0.003317 | -0.002119 | |
| Clean ECE (equal-mass) | 3 | 0.048462 | 0.048319 | 0.048814 | -0.000143 | +0.000495 | **inconclusive at 3 seeds** (unchanged) |
| Clean classwise ECE | 1 | 0.009279 | 0.009693 | 0.009434 | +0.000414 | **-0.000259** | |
| Clean classwise ECE | 2 | 0.008888 | 0.009624 | 0.009210 | +0.000736 | -0.000414 | |
| Clean classwise ECE | 3 | 0.009390 | 0.009447 | 0.009219 | +0.0000570 | -0.000228 | **inconclusive at 3 seeds** (CHANGED from "Training time explains it") |

## What changes

- **Clean ECE (equal-mass): no change.** Already "inconclusive at 3 seeds" in both versions
  -- seed 1's `c-b` sign flips from + to -, but the label was already failing on seed 3's
  `b-a` being negative (not 3/3 positive), so the outcome was never going to be anything but
  inconclusive regardless of seed 1's exact value.
- **Clean classwise ECE: the headline label changes.** Rerun-only gives
  "Training time explains it" (`c-b` signs +, -, - = mixed, satisfying that label). Using
  seed 1's original value instead gives `c-b` signs -, -, - (all three negative, no longer
  mixed) -- which satisfies neither "Training time explains it" (needs mixed signs) nor
  "Pruning adds an effect" (needs all three positive), so the outcome becomes
  **"inconclusive at 3 seeds"**.

This means the one directional conclusion the recovery-control analysis currently reports
("Training time explains it" for classwise ECE) is **not robust** to which version of seed
1's pruned run is used -- it depends on a non-reproducing result. `results/recovery_control_report.md`
itself is unchanged (not regenerated, per instructions); this file documents the sensitivity
separately.

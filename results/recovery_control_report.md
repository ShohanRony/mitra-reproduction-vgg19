# Recovery-control report

Generated automatically by `scripts/analyze_recovery_control.py`. Exploratory, 3 seeds, directional only. No p-values, no TOST.

## Replication check (Step 4)

| Seed | Arm | Bit-identical | Largest diff | Diff path |
|---|---|---|---|---|
| 1 | baseline | True | 0.0 | None |
| 1 | pruned30_recovered | False | 19 | .clean.equal_width.bins[9].count |
| 2 | baseline | True | 0.0 | None |
| 2 | pruned30_recovered | True | 0.0 | None |
| 3 | baseline | True | 0.0 | None |
| 3 | pruned30_recovered | True | 0.0 | None |

Note: seed(s) [2] were resumed at least once after an interruption (see results_rerun/resume_log.csv) -- resumed seeds may differ slightly from a single uninterrupted run due to RNG-state granularity at the resume boundary. Seed 2 was resumed once: baseline phase, epoch 41, after a clean systemd-poweroff on 2026-10-19 (not a crash/OOM/suspend) -- see docs/deviations.md item 8a.


## Per-seed differences, clean metrics

| Seed | Metric | a | b | c | c-a | b-a | c-b |
|---|---|---|---|---|---|---|---|
| 1 | clean_accuracy | 0.937500 | 0.937600 | 0.937100 | -0.000400 | +0.000100 | -0.000500 |
| 1 | clean_ece_equal_mass | 0.047083 | 0.048210 | 0.048810 | +0.001728 | +0.001127 | +0.000600 |
| 1 | clean_ece_equal_width | 0.047026 | 0.048185 | 0.048715 | +0.001689 | +0.001159 | +0.000530 |
| 1 | clean_classwise_ece | 0.009279 | 0.009693 | 0.009698 | +0.000420 | +0.000414 | +0.000005 |
| 2 | clean_accuracy | 0.938000 | 0.935800 | 0.938600 | +0.000600 | -0.002200 | +0.002800 |
| 2 | clean_ece_equal_mass | 0.046155 | 0.049472 | 0.047353 | +0.001198 | +0.003317 | -0.002119 |
| 2 | clean_ece_equal_width | 0.046155 | 0.049472 | 0.047518 | +0.001363 | +0.003317 | -0.001954 |
| 2 | clean_classwise_ece | 0.008888 | 0.009624 | 0.009210 | +0.000321 | +0.000736 | -0.000414 |
| 3 | clean_accuracy | 0.936100 | 0.937100 | 0.936500 | +0.000400 | +0.001000 | -0.000600 |
| 3 | clean_ece_equal_mass | 0.048462 | 0.048319 | 0.048814 | +0.000352 | -0.000143 | +0.000495 |
| 3 | clean_ece_equal_width | 0.048438 | 0.048319 | 0.048814 | +0.000376 | -0.000119 | +0.000495 |
| 3 | clean_classwise_ece | 0.009390 | 0.009447 | 0.009219 | -0.000171 | +0.000057 | -0.000228 |

## Per-seed differences, corruption metrics (by severity)

| Seed | Metric | Severity | a | b | c | c-a | b-a | c-b |
|---|---|---|---|---|---|---|---|---|
| 1 | pooled_corruption_ece_equal_mass | 1 | 0.101146 | 0.100214 | 0.101482 | +0.000335 | -0.000932 | +0.001268 |
| 1 | mpc | 1 | 0.869580 | 0.872413 | 0.870387 | +0.000807 | +0.002833 | -0.002027 |
| 1 | pooled_corruption_ece_equal_mass | 2 | 0.141453 | 0.139857 | 0.142091 | +0.000638 | -0.001596 | +0.002234 |
| 1 | mpc | 2 | 0.819613 | 0.823587 | 0.820733 | +0.001120 | +0.003973 | -0.002853 |
| 1 | pooled_corruption_ece_equal_mass | 3 | 0.193733 | 0.189993 | 0.191829 | -0.001904 | -0.003740 | +0.001836 |
| 1 | mpc | 3 | 0.757280 | 0.763187 | 0.760827 | +0.003547 | +0.005907 | -0.002360 |
| 1 | pooled_corruption_ece_equal_mass | 4 | 0.253866 | 0.249507 | 0.250883 | -0.002983 | -0.004359 | +0.001376 |
| 1 | mpc | 4 | 0.685147 | 0.691927 | 0.690140 | +0.004993 | +0.006780 | -0.001787 |
| 1 | pooled_corruption_ece_equal_mass | 5 | 0.356420 | 0.351802 | 0.353185 | -0.003235 | -0.004619 | +0.001384 |
| 1 | mpc | 5 | 0.568267 | 0.576053 | 0.573900 | +0.005633 | +0.007787 | -0.002153 |
| 2 | pooled_corruption_ece_equal_mass | 1 | 0.101633 | 0.103873 | 0.103481 | +0.001848 | +0.002240 | -0.000393 |
| 2 | mpc | 1 | 0.868367 | 0.868000 | 0.868367 | +0.000000 | -0.000367 | +0.000367 |
| 2 | pooled_corruption_ece_equal_mass | 2 | 0.146479 | 0.148353 | 0.148397 | +0.001918 | +0.001874 | +0.000044 |
| 2 | mpc | 2 | 0.813200 | 0.814060 | 0.814140 | +0.000940 | +0.000860 | +0.000080 |
| 2 | pooled_corruption_ece_equal_mass | 3 | 0.199105 | 0.202360 | 0.203731 | +0.004627 | +0.003255 | +0.001371 |
| 2 | mpc | 3 | 0.750947 | 0.750840 | 0.749347 | -0.001600 | -0.000107 | -0.001493 |
| 2 | pooled_corruption_ece_equal_mass | 4 | 0.257405 | 0.262680 | 0.266021 | +0.008616 | +0.005276 | +0.003340 |
| 2 | mpc | 4 | 0.682293 | 0.680453 | 0.677293 | -0.005000 | -0.001840 | -0.003160 |
| 2 | pooled_corruption_ece_equal_mass | 5 | 0.351752 | 0.361339 | 0.365106 | +0.013354 | +0.009587 | +0.003767 |
| 2 | mpc | 5 | 0.569747 | 0.565807 | 0.561980 | -0.007767 | -0.003940 | -0.003827 |
| 3 | pooled_corruption_ece_equal_mass | 1 | 0.104322 | 0.106281 | 0.107773 | +0.003451 | +0.001958 | +0.001493 |
| 3 | mpc | 1 | 0.865333 | 0.864820 | 0.863220 | -0.002113 | -0.000513 | -0.001600 |
| 3 | pooled_corruption_ece_equal_mass | 2 | 0.149161 | 0.152294 | 0.154818 | +0.005658 | +0.003133 | +0.002524 |
| 3 | mpc | 2 | 0.810847 | 0.809333 | 0.806800 | -0.004047 | -0.001513 | -0.002533 |
| 3 | pooled_corruption_ece_equal_mass | 3 | 0.201404 | 0.204831 | 0.209336 | +0.007932 | +0.003427 | +0.004505 |
| 3 | mpc | 3 | 0.749367 | 0.747580 | 0.743693 | -0.005673 | -0.001787 | -0.003887 |
| 3 | pooled_corruption_ece_equal_mass | 4 | 0.263683 | 0.267773 | 0.273038 | +0.009356 | +0.004090 | +0.005266 |
| 3 | mpc | 4 | 0.676073 | 0.673920 | 0.669560 | -0.006513 | -0.002153 | -0.004360 |
| 3 | pooled_corruption_ece_equal_mass | 5 | 0.367092 | 0.373022 | 0.378822 | +0.011730 | +0.005929 | +0.005800 |
| 3 | mpc | 5 | 0.558480 | 0.554873 | 0.551220 | -0.007260 | -0.003607 | -0.003653 |

## Interpretation rule outcome (fixed in advance, docs/recovery_control_plan.md)

- Clean equal-mass ECE: **inconclusive at 3 seeds**
- Clean classwise ECE: **Training time explains it**

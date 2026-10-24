# Diagnostic: pruned30_recovered repeat for seed 1

Diagnostic only -- not part of the main analysis. See `docs/deviations.md` item 9.

Path used for staging repeatA/repeatB: **A** (original seed1 manifest, `recovery_control: false`, accepted by the resume guard without `--recovery-control`; the `results_rerun`-sourced staging attempt was rejected and kept as `repeatA_rejected_stage` -- see deviations log). No fallback-B extra `unpruned_extra40_control` arm applies since Path A was used.

| metric | original | rerun | repeatA | repeatB |
|---|---|---|---|---|
| clean accuracy | 0.9373000000 | 0.9371000000 | 0.9373000000 | 0.9373000000 |
| equal-mass ECE | 0.0478639350 | 0.0488102287 | 0.0478639350 | 0.0478639350 |
| equal-width ECE | 0.0477668815 | 0.0487148865 | 0.0477668815 | 0.0477668815 |
| classwise ECE | 0.0094340164 | 0.0096981222 | 0.0094340164 | 0.0094340164 |
| first epoch train loss differs from original | - | 1 | none (all 40 epochs match) | none (all 40 epochs match) |
| first epoch train loss differs from rerun | 1 | - | 1 | 1 |
| bit-identical to rerun | no | - | no | no |
| bit-identical to original | - | no | yes | yes |

## Environment (not captured by manifest.json)

Measured live in this environment, which ran repeatA and repeatB (original and rerun ran in the same environment per their own manifests' recorded `versions` + `gpu_name`, but did not record CUDA/cuDNN/driver):

- torch: 2.5.1+cu124
- CUDA: 12.4
- cuDNN: 90100
- driver: 595.84
- GPU: NVIDIA GeForce RTX 3050 6GB Laptop GPU


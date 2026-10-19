# Recovery-control: means and SDs across 3 seeds (descriptive only)

No p-values, no TOST. Sample standard deviation (n-1, 3 seeds -> df=2).

## Clean metrics: mean ± SD across seeds

| Metric | a (mean±SD) | b (mean±SD) | c (mean±SD) | c-a (mean±SD) | b-a (mean±SD) | c-b (mean±SD) |
|---|---|---|---|---|---|---|
| Clean ECE (equal-mass) | 0.047233 ± 0.001161 | 0.048667 ± 0.000699 | 0.048326 ± 0.000842 | +0.001093 ± 0.000694 | +0.001434 ± 0.001750 | -0.000341 ± 0.001540 |
| Clean classwise ECE | 0.009186 ± 0.000264 | 0.009588 ± 0.000127 | 0.009376 ± 0.000279 | +0.000190 ± 0.000317 | +0.000402 ± 0.000339 | -0.000212 ± 0.000210 |
| Clean accuracy | 0.937200 ± 0.000985 | 0.936833 ± 0.000929 | 0.937400 ± 0.001082 | +0.000200 ± 0.000529 | -0.000367 ± 0.001650 | +0.000567 ± 0.001935 |

## Sign agreement of (c-b) across the 3 seeds, corruption metrics

| Metric | Severity | Seed 1 sign | Seed 2 sign | Seed 3 sign | Agreement |
|---|---|---|---|---|---|
| Pooled corruption ECE (equal-mass) | 1 | + | - | + | 2/3 agree |
| Pooled corruption ECE (equal-mass) | 2 | + | + | + | 3/3 same sign |
| Pooled corruption ECE (equal-mass) | 3 | + | + | + | 3/3 same sign |
| Pooled corruption ECE (equal-mass) | 4 | + | + | + | 3/3 same sign |
| Pooled corruption ECE (equal-mass) | 5 | + | + | + | 3/3 same sign |
| mPC | 1 | - | + | - | 2/3 agree |
| mPC | 2 | - | + | - | 2/3 agree |
| mPC | 3 | - | - | - | 3/3 same sign |
| mPC | 4 | - | - | - | 3/3 same sign |
| mPC | 5 | - | - | - | 3/3 same sign |

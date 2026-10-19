#!/usr/bin/env python3
"""Steps 4-5 of the recovery-control task, fully automated (no agent involved).

1. Replication check: results_rerun/seedN/results.json vs results/seedN/results.json
   for arms a (baseline) and c (pruned30_recovered).
2. Classwise ECE on all three arms of results_rerun.
3. (c-a), (b-a), (c-b) per seed for the metrics listed in docs/recovery_control_plan.md.
4. Apply the interpretation rule exactly as written, as code.
5. Write results/recovery_control_summary.csv and results/recovery_control_report.md.
"""
import csv
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from scripts.classwise_ece import run_one  # noqa: E402

ORIGINAL = REPO / "results"
RERUN = REPO / "results_rerun"
SEEDS = [1, 2, 3]
ARM_A, ARM_B, ARM_C = "baseline", "unpruned_extra40_control", "pruned30_recovered"
SEVERITIES = [1, 2, 3, 4, 5]


def load_json(p):
    return json.loads(Path(p).read_text())


def deep_max_diff(a, b, path=""):
    worst = (0.0, None)
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b:
                d = deep_max_diff(a[k], b[k], f"{path}.{k}")
                if d[0] > worst[0]:
                    worst = d
    elif isinstance(a, list) and isinstance(b, list):
        for i, (x, y) in enumerate(zip(a, b)):
            d = deep_max_diff(x, y, f"{path}[{i}]")
            if d[0] > worst[0]:
                worst = d
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        diff = abs(a - b)
        if diff > worst[0]:
            worst = (diff, path)
    return worst


def replication_check():
    rows = []
    for seed in SEEDS:
        orig_path = ORIGINAL / f"seed{seed}" / "results.json"
        rerun_path = RERUN / f"seed{seed}" / "results.json"
        if not rerun_path.exists():
            rows.append({"seed": seed, "arm": None, "bit_identical": None,
                         "largest_diff": None, "largest_diff_path": "rerun results.json missing"})
            continue
        orig, rerun = load_json(orig_path), load_json(rerun_path)
        for arm in (ARM_A, ARM_C):
            o, r = orig.get(arm), rerun.get(arm)
            identical = o == r
            diff, dpath = (0.0, None) if identical else deep_max_diff(o, r)
            rows.append({"seed": seed, "arm": arm, "bit_identical": identical,
                         "largest_diff": diff, "largest_diff_path": dpath})
    return rows


def resumed_seeds():
    """Real resumes only. 2026-10-17 rows are a self-inflicted, already-fixed
    orchestration bug: seed 1 was already complete when these ran, so they
    never resumed an interrupted run, they just failed instantly on
    run_experiment.py's own dirty-checkout guard (see docs/deviations.md
    item 6). Excluded by date so they don't masquerade as a real resume.
    The one real event (seed 2, baseline epoch 41, after a clean
    systemd-poweroff) is logged with utc 2026-10-18T19:22:18Z -- UTC date
    2026-10-18 because of the +0600 local timezone, even though it's
    documented by local calendar date as 2026-10-19 (docs/deviations.md
    item 8a). Excluding by the known-stale date, not by requiring a
    particular date prefix, avoids that UTC/local mismatch.
    """
    log = RERUN / "resume_log.csv"
    if not log.exists():
        return []
    with open(log) as f:
        return sorted({int(r["seed"]) for r in csv.DictReader(f)
                        if not r["utc"].startswith("2026-10-17")})


def compute_classwise(seed):
    out = {}
    for arm in (ARM_A, ARM_B, ARM_C):
        pred_dir = RERUN / f"seed{seed}" / "predictions" / arm
        out[arm] = run_one(pred_dir)
    return out


def metric_rows_for_seed(seed, results, classwise):
    rows = []

    def add(metric, condition, a, b, c):
        rows.append({
            "seed": seed, "metric": metric, "condition": condition,
            "a_baseline": a, "b_unpruned_extra40": b, "c_pruned30_recovered": c,
            "c_minus_a": c - a, "b_minus_a": b - a, "c_minus_b": c - b,
        })

    a, b, c = (results[arm] for arm in (ARM_A, ARM_B, ARM_C))
    add("clean_accuracy", "clean", a["clean"]["accuracy"], b["clean"]["accuracy"], c["clean"]["accuracy"])
    add("clean_ece_equal_mass", "clean",
        a["clean"]["equal_mass"]["ece"], b["clean"]["equal_mass"]["ece"], c["clean"]["equal_mass"]["ece"])
    add("clean_ece_equal_width", "clean",
        a["clean"]["equal_width"]["ece"], b["clean"]["equal_width"]["ece"], c["clean"]["equal_width"]["ece"])

    ca, cb, cc = (classwise[arm] for arm in (ARM_A, ARM_B, ARM_C))
    add("clean_classwise_ece", "clean",
        ca["clean"]["classwise_ece_mean"], cb["clean"]["classwise_ece_mean"], cc["clean"]["classwise_ece_mean"])

    for sev in SEVERITIES:
        s = str(sev)
        add("pooled_corruption_ece_equal_mass", f"severity_{sev}",
            a["corruptions_by_severity"][s]["pooled_ece_equal_mass"],
            b["corruptions_by_severity"][s]["pooled_ece_equal_mass"],
            c["corruptions_by_severity"][s]["pooled_ece_equal_mass"])
        add("mpc", f"severity_{sev}",
            a["corruptions_by_severity"][s]["mpc"],
            b["corruptions_by_severity"][s]["mpc"],
            c["corruptions_by_severity"][s]["mpc"])

    return rows


def apply_interpretation_rule(deltas_b_minus_a, deltas_c_minus_b):
    """Exactly the rule in docs/recovery_control_plan.md, as code."""
    b_minus_a_all_positive = all(d > 0 for d in deltas_b_minus_a)
    c_minus_b_signs = {d > 0 for d in deltas_c_minus_b}
    c_minus_b_mixed = len(c_minus_b_signs) > 1
    c_minus_b_all_positive = all(d > 0 for d in deltas_c_minus_b)

    if b_minus_a_all_positive and c_minus_b_mixed:
        return "Training time explains it"
    if c_minus_b_all_positive:
        return "Pruning adds an effect"
    return "inconclusive at 3 seeds"


def main():
    out_dir = REPO / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    repl_rows = replication_check()

    all_rows = []
    for seed in SEEDS:
        results = load_json(RERUN / f"seed{seed}" / "results.json")
        classwise = compute_classwise(seed)
        all_rows.extend(metric_rows_for_seed(seed, results, classwise))

    summary_path = out_dir / "recovery_control_summary.csv"
    with open(summary_path, "w", newline="") as f:
        fieldnames = ["seed", "metric", "condition", "a_baseline", "b_unpruned_extra40",
                      "c_pruned30_recovered", "c_minus_a", "b_minus_a", "c_minus_b"]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(all_rows)

    def deltas(metric, condition, key):
        return [r[key] for r in all_rows if r["metric"] == metric and r["condition"] == condition]

    ece_rule = apply_interpretation_rule(
        deltas("clean_ece_equal_mass", "clean", "b_minus_a"),
        deltas("clean_ece_equal_mass", "clean", "c_minus_b"))
    classwise_rule = apply_interpretation_rule(
        deltas("clean_classwise_ece", "clean", "b_minus_a"),
        deltas("clean_classwise_ece", "clean", "c_minus_b"))

    print(f"Interpretation rule outcome, clean equal-mass ECE: {ece_rule}")
    print(f"Interpretation rule outcome, clean classwise ECE: {classwise_rule}")

    resumed = resumed_seeds()

    report_path = out_dir / "recovery_control_report.md"
    lines = []
    lines.append("# Recovery-control report\n")
    lines.append("Generated automatically by `scripts/analyze_recovery_control.py`. "
                  "Exploratory, 3 seeds, directional only. No p-values, no TOST.\n")

    lines.append("## Replication check (Step 4)\n")
    lines.append("| Seed | Arm | Bit-identical | Largest diff | Diff path |")
    lines.append("|---|---|---|---|---|")
    for r in repl_rows:
        lines.append(f"| {r['seed']} | {r['arm']} | {r['bit_identical']} | "
                     f"{r['largest_diff']} | {r['largest_diff_path']} |")
    if resumed:
        lines.append(f"\nNote: seed(s) {resumed} were resumed at least once after an interruption "
                     "(see results_rerun/resume_log.csv) -- resumed seeds may differ slightly "
                     "from a single uninterrupted run due to RNG-state granularity at the resume boundary. "
                     "Seed 2 was resumed once: baseline phase, epoch 41, after a clean systemd-poweroff "
                     "on 2026-10-19 (not a crash/OOM/suspend) -- see docs/deviations.md item 8a.\n")
    else:
        lines.append("\nNo seed required a resume (results_rerun/resume_log.csv is empty or absent).\n")

    lines.append("\n## Per-seed differences, clean metrics\n")
    lines.append("| Seed | Metric | a | b | c | c-a | b-a | c-b |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for r in all_rows:
        if r["condition"] == "clean":
            lines.append(f"| {r['seed']} | {r['metric']} | {r['a_baseline']:.6f} | "
                         f"{r['b_unpruned_extra40']:.6f} | {r['c_pruned30_recovered']:.6f} | "
                         f"{r['c_minus_a']:+.6f} | {r['b_minus_a']:+.6f} | {r['c_minus_b']:+.6f} |")

    lines.append("\n## Per-seed differences, corruption metrics (by severity)\n")
    lines.append("| Seed | Metric | Severity | a | b | c | c-a | b-a | c-b |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for r in all_rows:
        if r["condition"].startswith("severity_"):
            sev = r["condition"].split("_")[1]
            lines.append(f"| {r['seed']} | {r['metric']} | {sev} | {r['a_baseline']:.6f} | "
                         f"{r['b_unpruned_extra40']:.6f} | {r['c_pruned30_recovered']:.6f} | "
                         f"{r['c_minus_a']:+.6f} | {r['b_minus_a']:+.6f} | {r['c_minus_b']:+.6f} |")

    lines.append("\n## Interpretation rule outcome (fixed in advance, docs/recovery_control_plan.md)\n")
    lines.append(f"- Clean equal-mass ECE: **{ece_rule}**")
    lines.append(f"- Clean classwise ECE: **{classwise_rule}**")

    report_path.write_text("\n".join(lines) + "\n")
    print(f"wrote {summary_path} and {report_path}")


if __name__ == "__main__":
    main()

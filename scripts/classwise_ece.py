"""Classwise ECE (one-vs-rest, equal-mass, 10 bins), computed from existing
per-example predictions. Reads .npz files read-only; never writes to the
predictions directories.

Definition: for each class k, confidence = probabilities[:, k],
correct = (labels == k). Classwise ECE = mean of calibration(...)["ece"]
over the 10 classes. Uses the existing calibration() from src/metrics.py.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.metrics import calibration

CORRUPTIONS = [
    "gaussian_noise", "shot_noise", "impulse_noise", "defocus_blur", "glass_blur",
    "motion_blur", "zoom_blur", "snow", "frost", "fog", "brightness", "contrast",
    "elastic_transform", "pixelate", "jpeg_compression",
]


def classwise_ece(probabilities, labels, n_classes=10):
    per_class = []
    for k in range(n_classes):
        confidence = probabilities[:, k]
        correct = (labels == k).astype(np.float64)
        per_class.append(calibration(confidence, correct, n_bins=10, scheme="equal_mass")["ece"])
    worst_idx = int(np.argmax(per_class))
    return {
        "classwise_ece_mean": float(np.mean(per_class)),
        "per_class_ece": [float(x) for x in per_class],
        "worst_class": worst_idx,
        "worst_class_ece": float(per_class[worst_idx]),
    }


def pooled_corruption_classwise_ece(pred_dir, severity, n_classes=10):
    probs, labels = [], []
    for name in CORRUPTIONS:
        with np.load(pred_dir / f"{name}_s{severity}.npz") as z:
            probs.append(z["probabilities"])
            labels.append(z["labels"])
    return classwise_ece(np.concatenate(probs), np.concatenate(labels), n_classes)


def run_one(pred_dir):
    with np.load(pred_dir / "clean.npz") as z:
        clean = classwise_ece(z["probabilities"], z["labels"])
    by_severity = {
        str(s): pooled_corruption_classwise_ece(pred_dir, s) for s in range(1, 6)
    }
    return {"clean": clean, "corruptions_by_severity": by_severity}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions-root", type=Path, required=True,
                     help="Dir containing seed1/predictions, seed2/predictions, seed3/predictions")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--arms", nargs="+", default=["baseline", "pruned30_recovered"])
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    results = {}
    for seed in args.seeds:
        results[seed] = {}
        for arm in args.arms:
            pred_dir = args.predictions_root / f"seed{seed}" / "predictions" / arm
            r = run_one(pred_dir)
            results[seed][arm] = r
            rows.append({
                "seed": seed, "arm": arm, "condition": "clean",
                "classwise_ece_mean": r["clean"]["classwise_ece_mean"],
                "worst_class": r["clean"]["worst_class"],
                "worst_class_ece": r["clean"]["worst_class_ece"],
            })
            for sev, sv in r["corruptions_by_severity"].items():
                rows.append({
                    "seed": seed, "arm": arm, "condition": f"severity_{sev}",
                    "classwise_ece_mean": sv["classwise_ece_mean"],
                    "worst_class": sv["worst_class"],
                    "worst_class_ece": sv["worst_class_ece"],
                })

    (args.out / "classwise_ece.json").write_text(json.dumps(results, indent=2))
    with open(args.out / "classwise_ece.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["seed", "arm", "condition", "classwise_ece_mean",
                                          "worst_class", "worst_class_ece"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {args.out/'classwise_ece.json'} and {args.out/'classwise_ece.csv'} ({len(rows)} rows)")


if __name__ == "__main__":
    main()

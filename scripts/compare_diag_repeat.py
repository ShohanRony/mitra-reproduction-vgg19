#!/usr/bin/env python3
"""Diagnostic only -- not part of the main analysis (see docs/deviations.md item 9).

Compares the pruned30_recovered phase for seed 1 across four sources:
  original  -- /home/shohan/research/mitra-reproduction/results/seed1
  rerun     -- results_rerun/seed1  (the separate recovery-control rerun)
  repeatA   -- staged from the original, this diagnostic
  repeatB   -- staged from the original, this diagnostic

Writes results/diag_repeat_seed1.md.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.metrics import calibration

ORIGINAL = Path("/home/shohan/research/mitra-reproduction/results/seed1")
RERUN = REPO / "results_rerun" / "seed1"
DRIVE = Path("/media/shohan/76A0A683A0A64987/mitra_diag_repeats")
REPEAT_A = DRIVE / "repeatA"
REPEAT_B = DRIVE / "repeatB"
PHASE = "pruned30_recovered"
EPOCHS = 40
SOURCES = [("original", ORIGINAL), ("rerun", RERUN), ("repeatA", REPEAT_A), ("repeatB", REPEAT_B)]


def load_json(p):
    return json.loads(Path(p).read_text())


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def classwise_ece_mean(probs, labels, n_classes=10):
    per_class = []
    for k in range(n_classes):
        confidence = probs[:, k]
        correct = (labels == k).astype(np.float64)
        per_class.append(calibration(confidence, correct, n_bins=10, scheme="equal_mass")["ece"])
    return float(np.mean(per_class))


def clean_metrics(root):
    m = load_json(root / "metrics" / PHASE / "clean.json")
    with np.load(root / "predictions" / PHASE / "clean.npz") as z:
        probs, labels = z["probabilities"], z["labels"]
    return {
        "accuracy": m["accuracy"],
        "equal_mass_ece": m["equal_mass"]["ece"],
        "equal_width_ece": m["equal_width"]["ece"],
        "classwise_ece": classwise_ece_mean(probs, labels),
    }


def epoch_losses(root):
    losses = {}
    for e in range(1, EPOCHS + 1):
        p = root / "epochs" / f"{PHASE}_{e:03}.json"
        losses[e] = load_json(p)["loss"] if p.exists() else None
    return losses


def first_divergent_epoch(losses_a, losses_b):
    for e in range(1, EPOCHS + 1):
        a, b = losses_a.get(e), losses_b.get(e)
        if a is None or b is None:
            return f"epoch {e} missing"
        if a != b:
            return str(e)
    return "none (all 40 epochs match)"


def checkpoint_sha(root):
    p = root / "checkpoints" / f"{PHASE}_last.pt"
    return sha256_file(p) if p.exists() else None


def fmt(x):
    if isinstance(x, float):
        return f"{x:.10f}"
    return "-" if x is None else str(x)


def main():
    metrics = {name: clean_metrics(root) for name, root in SOURCES}
    losses = {name: epoch_losses(root) for name, root in SOURCES}
    hashes = {name: checkpoint_sha(root) for name, root in SOURCES}

    PY = "/home/shohan/research/mitra-reproduction/.venv/bin/python"
    import torch
    live_versions = {
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "cudnn": torch.backends.cudnn.version(),
        "driver": subprocess.run(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            capture_output=True, text=True).stdout.strip(),
        "gpu_name": subprocess.run(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True, text=True).stdout.strip(),
    }

    names = ["original", "rerun", "repeatA", "repeatB"]
    cols = {n: i for i, n in enumerate(names)}

    rows = []
    rows.append(("clean accuracy", [fmt(metrics[n]["accuracy"]) for n in names]))
    rows.append(("equal-mass ECE", [fmt(metrics[n]["equal_mass_ece"]) for n in names]))
    rows.append(("equal-width ECE", [fmt(metrics[n]["equal_width_ece"]) for n in names]))
    rows.append(("classwise ECE", [fmt(metrics[n]["classwise_ece"]) for n in names]))

    diff_vs_original = [
        "-" if n == "original" else first_divergent_epoch(losses["original"], losses[n])
        for n in names
    ]
    rows.append(("first epoch train loss differs from original", diff_vs_original))

    diff_vs_rerun = [
        "-" if n == "rerun" else first_divergent_epoch(losses["rerun"], losses[n])
        for n in names
    ]
    rows.append(("first epoch train loss differs from rerun", diff_vs_rerun))

    bit_identical_to_rerun = [
        "-" if n == "rerun" else ("yes" if hashes[n] == hashes["rerun"] else "no")
        for n in names
    ]
    rows.append(("bit-identical to rerun", bit_identical_to_rerun))

    bit_identical_to_original = [
        "-" if n == "original" else ("yes" if hashes[n] == hashes["original"] else "no")
        for n in names
    ]
    rows.append(("bit-identical to original", bit_identical_to_original))

    lines = []
    lines.append("# Diagnostic: pruned30_recovered repeat for seed 1")
    lines.append("")
    lines.append("Diagnostic only -- not part of the main analysis. See `docs/deviations.md` item 9.")
    lines.append("")
    lines.append("Path used for staging repeatA/repeatB: **A** "
                  "(original seed1 manifest, `recovery_control: false`, accepted by the "
                  "resume guard without `--recovery-control`; the `results_rerun`-sourced "
                  "staging attempt was rejected and kept as `repeatA_rejected_stage` -- "
                  "see deviations log). No fallback-B extra `unpruned_extra40_control` "
                  "arm applies since Path A was used.")
    lines.append("")
    lines.append("| metric | original | rerun | repeatA | repeatB |")
    lines.append("|---|---|---|---|---|")
    for label, values in rows:
        lines.append("| " + label + " | " + " | ".join(values) + " |")
    lines.append("")
    lines.append("## Environment (not captured by manifest.json)")
    lines.append("")
    lines.append("Measured live in this environment, which ran repeatA and repeatB "
                  "(original and rerun ran in the same environment per their own manifests' "
                  "recorded `versions` + `gpu_name`, but did not record CUDA/cuDNN/driver):")
    lines.append("")
    lines.append(f"- torch: {live_versions['torch']}")
    lines.append(f"- CUDA: {live_versions['cuda']}")
    lines.append(f"- cuDNN: {live_versions['cudnn']}")
    lines.append(f"- driver: {live_versions['driver']}")
    lines.append(f"- GPU: {live_versions['gpu_name']}")
    lines.append("")

    out_path = REPO / "results" / "diag_repeat_seed1.md"
    out_path.write_text("\n".join(lines) + "\n")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()

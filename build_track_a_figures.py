#!/usr/bin/env python3
"""Build truthful Track A evidence figures from the archived CSV.

Track A is an inference-time, frozen-Base anchor experiment. The archive has
aggregate group metrics but no optimizer history or sample-level predictions.
The two audit figures therefore show the evidence boundary instead of
inventing a loss curve or scatter points.
"""
from __future__ import annotations
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parent
CSV = ROOT / "data" / "track_a_groups.csv"
PLOTS = ROOT / "plots"

def read_header() -> list[str]:
    with CSV.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.reader(fh))[0]

def save_clean(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white", metadata={})
    plt.close(fig)
    with Image.open(path) as image:
        pixels = image.convert("RGBA")
        pixels.save(path, format="PNG", optimize=True)

def loss_audit(header: list[str]) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.5, 0.82, "Track A training / validation loss audit", ha="center", va="center", fontsize=18, weight="bold", color="#17365D")
    ax.text(0.5, 0.64, "No Track A loss curve is available in the archived project data", ha="center", va="center", fontsize=14, color="#C00000")
    ax.text(0.5, 0.48, "Track A reuses a frozen Base checkpoint and performs no retraining.\nThe source CSV stores group-level metrics only, so an optimizer history\n(train_loss or validation_loss by step) cannot be reconstructed.", ha="center", va="center", fontsize=12, color="#333333", linespacing=1.5)
    ax.text(0.5, 0.18, "Evidence checked: data/track_a_groups.csv columns = " + ", ".join(header), ha="center", va="center", fontsize=8.5, color="#666666", wrap=True)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("#B7C9E2")
        spine.set_linewidth(1.5)
    save_clean(fig, PLOTS / "track_a_training_validation_loss_audit.png")

def scatter_audit(header: list[str]) -> None:
    fig, ax = plt.subplots(figsize=(7.8, 6.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Target expression (sample-level values not archived)", fontsize=10)
    ax.set_ylabel("Prediction (sample-level values not archived)", fontsize=10)
    ax.grid(True, color="#E6E6E6", linewidth=0.8)
    ax.text(0.5, 0.68, "Prediction-vs-target scatter audit", ha="center", va="center", fontsize=16, weight="bold", color="#17365D")
    ax.text(0.5, 0.50, "No valid points to plot", ha="center", va="center", fontsize=15, color="#C00000")
    ax.text(0.5, 0.33, "track_a_groups.csv has no y_true / y_pred arrays\nor per-cell prediction table.\nPoints would be fabricated, so the panel is intentionally empty.", ha="center", va="center", fontsize=11.5, color="#333333", linespacing=1.5)
    ax.text(0.5, 0.10, "Available evidence is aggregate Cosine, MMD PCA, RMSE, same_r and win_public_mean.", ha="center", va="center", fontsize=8.5, color="#666666")
    save_clean(fig, PLOTS / "track_a_prediction_target_scatter_audit.png")

if __name__ == "__main__":
    columns = read_header()
    loss_audit(columns)
    scatter_audit(columns)
    print("Wrote Track A audit figures from", CSV)

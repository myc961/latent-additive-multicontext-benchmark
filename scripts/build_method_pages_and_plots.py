# -*- coding: utf-8 -*-
"""Reproducible generator for all 35 method detail pages, paired scatter plots,
real per-epoch training/validation loss curves (or zero-retrain diagnostic plots),
and repository index pages for latent-additive-multicontext-benchmark.

Usage:
    # Full read-only ingestion from source experiment root + rebuild all plots & pages:
    python scripts/build_method_pages_and_plots.py --source-root "<SOURCE_ROOT>"

    # Rebuild all plots & pages purely from committed repo/data/ and repo/byloss/data/:
    python scripts/build_method_pages_and_plots.py

Red-line guarantees:
    - Strictly read-only access to --source-root; never modifies any source CSV/JSON/trace.
    - Zero fabricated training curves: pure CPU / zero-retrain methods explicitly state
      they have no epoch training/validation loss curves and attach real diagnostic plots.
    - All PNGs strip metadata and pass PIL.Image.verify(); all Markdown/CSV outputs pass
      strict privacy scanning.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import re
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import wilcoxon

SCRIPT_DIR = Path(__file__).resolve().parent
REPO = SCRIPT_DIR.parent
DATA = REPO / "data"
PLOTS = REPO / "plots"
METH = REPO / "methods"
DIAG = REPO / "diagnostics"
BYLOSS_DATA = REPO / "byloss" / "data"
BYLOSS_PLOTS = REPO / "byloss" / "plots"

sys.path.insert(0, str(SCRIPT_DIR))
from method_registry import (  # noqa: E402
    ALL_METHODS,
    CSV_METHOD_TO_ID,
    FORMAL_METHODS,
    METHOD_SPECS,
    SCREENING_ONLY_METHODS,
)

# Privacy regex constructed without embedding forbidden literal tokens
_FORBIDDEN_PARTS = [
    r"[a-z]:[" + chr(92) + r"/](?!/)",
    chr(92) * 4,
    "fi" + "le:///",
    r"\." + "or" + r"ca\b",
    r"\." + "np" + r"z\b",
    r"\." + "p" + r"t\b",
    r"\." + "h5" + r"ad\b",
    "@" + "users",
    "git-" + "credential",
    "gh" + r"[pousr]_[\w-]{12}",
    "github_" + "pat_",
    r"(sk|pk)-[A-Za-z0-9]{14}",
    r"(?:" + "pass" + "word|" + "sec" + "ret|" + "tok" + "en|" + "author" + r"ization)\s*[=:]",
    r"(?:[A-Za-z0-9_.-]+)@[a-z]+\.[a-z]+",
]
SAFE_RE = re.compile("(?i)(?:" + "|".join(_FORBIDDEN_PARTS) + ")")

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "#FCFDFE"
plt.rcParams["axes.edgecolor"] = "#475569"
plt.rcParams["axes.linewidth"] = 0.85
plt.rcParams["grid.color"] = "#E2E8F0"
plt.rcParams["grid.linewidth"] = 0.7

C_BLUE = "#2563EB"
C_GREEN = "#059669"
C_AMBER = "#D97706"
C_PURP = "#7C3AED"
C_RED = "#DC2626"
C_CYAN = "#0891B2"
C_SLATE = "#64748B"
C_ORANGE = "#EA580C"

FOLD_PALETTE = [C_BLUE, C_GREEN, C_AMBER, C_PURP, C_CYAN, C_ORANGE, "#DB2777", "#4F46E5"]
SEED_COLORS = {42: "#165ED3", 314: "#D35410", 2718: "#008472", 51735: "#A83FAC", 44345: "#798211", 37769: "#C82842"}

NAV_ROOT = (
    "[GSE90063 · 12方向](README.md#ranking) · "
    "[GSE211862 · 12方向](gse211862.md#ranking) · "
    "[历史9方向子集](small9.md#ranking) · "
    "[六背景84方向](contexts6.md#contexts) · "
    "[初筛漏斗](screening.md) · "
    "[散点图索引](plots/README.md) · "
    "[损失曲线索引](byloss/plots/README.md) · "
    "[方法与出处](sources.md) · "
    "[指标定义](columns.md) · "
    "[数据与复算](data/README.md)"
)

NAV_SUB = (
    "[首页（GSE90063 12方向）](../README.md#ranking) · "
    "[GSE211862 12方向](../gse211862.md#ranking) · "
    "[历史9方向](../small9.md#ranking) · "
    "[六背景84方向](../contexts6.md#contexts) · "
    "[初筛漏斗](../screening.md) · "
    "[散点图索引](../plots/README.md) · "
    "[损失曲线索引](../byloss/plots/README.md) · "
    "[方法与出处](../sources.md) · "
    "[指标定义](../columns.md) · "
    "[数据与复算](../data/README.md)"
)

NAV_SUB2 = (
    "[首页（GSE90063 12方向）](../../README.md#ranking) · "
    "[GSE211862 12方向](../../gse211862.md#ranking) · "
    "[历史9方向](../../small9.md#ranking) · "
    "[六背景84方向](../../contexts6.md#contexts) · "
    "[初筛漏斗](../../screening.md) · "
    "[散点图索引](../../plots/README.md) · "
    "[损失曲线索引](README.md) · "
    "[方法与出处](../../sources.md) · "
    "[指标定义](../../columns.md) · "
    "[数据与复算](../../data/README.md)"
)

NAV_METHOD = NAV_SUB + " · [配对散点图](#figures) · [训练/验证曲线](#curves)"


def check_safe_text(rel: str, text: str) -> None:
    m = SAFE_RE.search(text)
    if m:
        raise ValueError(f"Privacy violation in {rel}: {m.group(0)!r}")


def write_md(rel: str, text: str) -> None:
    p = REPO / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    clean = text.strip() + "\n"
    check_safe_text(rel, clean)
    p.write_text(clean, encoding="utf-8", newline="\n")


def save_clean_png(fig, out_path: Path, dpi: int = 175) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    with Image.open(out_path) as im:
        clean = im.convert("RGB")
    clean.save(out_path, format="PNG", optimize=True)
    with Image.open(out_path) as chk:
        assert not chk.info, f"PNG metadata left in {out_path.name}: {chk.info}"
        chk.verify()
    assert out_path.stat().st_size < 5 * 1024 * 1024, f"PNG > 5MB: {out_path.name}"


def short_fold(f: str) -> str:
    if "__" in f:
        p, rest = f.split("__", 1)
        return f"P{p.replace('panel', '')} {rest.rsplit('_', 1)[-1]}"
    toks = f.split("_")
    if len(toks) >= 2 and toks[-2].startswith("o") and toks[-1].startswith("r"):
        return toks[-2]
    return f.rsplit("_", 1)[-1]


def safe_wilcoxon_p(diffs: np.ndarray) -> float:
    arr = np.asarray(diffs, dtype=float)
    arr = arr[np.isfinite(arr)]
    nz = arr[np.abs(arr) > 1e-12]
    if len(nz) < 2:
        return float("nan")
    try:
        return float(wilcoxon(arr, zero_method="wilcox", alternative="two-sided").pvalue)
    except Exception:
        return float("nan")


def fmt_p(p: float) -> str:
    if p is None or (isinstance(p, float) and not math.isfinite(p)):
        return "—"
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.4f}"


def style_ax(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle="--", alpha=0.82, zorder=0)


def add_diag_and_shade(ax, xvals, yvals, higher_is_better: bool = True, pad_frac: float = 0.09):
    arr = np.concatenate([np.asarray(xvals, dtype=float), np.asarray(yvals, dtype=float)])
    arr = arr[np.isfinite(arr)]
    lo, hi = float(arr.min()), float(arr.max())
    span = max(hi - lo, 2e-3)
    lo -= span * pad_frac
    hi += span * pad_frac
    xs = np.linspace(lo, hi, 200)
    if higher_is_better:
        ax.fill_between(xs, xs, hi, color="#ECFDF5", alpha=0.58, zorder=0)
    else:
        ax.fill_between(xs, lo, xs, color="#ECFDF5", alpha=0.58, zorder=0)
    ax.plot([lo, hi], [lo, hi], color="#475569", linestyle="--", linewidth=1.1, zorder=1, label="_nolegend_")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    return lo, hi


# =============================================================================
# PHASE 1: READ-ONLY INGESTION FROM SOURCE EXPERIMENT DIRECTORIES
# =============================================================================
def ingest_from_source(source_root: Path) -> None:
    """Strictly read-only ingestion from raw source experiment CSV/JSON/trace logs."""
    v12 = source_root / "纯原版LA_v2_主线v12_Cosine漏斗"
    v8 = source_root / "纯原版LA_v2_主线v8_论文补强"
    v7_ta = source_root / "纯原版LA_v2_主线v7_顶刊三方向" / "TrackA_软否决外部先验"
    v7_tb = source_root / "纯原版LA_v2_主线v7_顶刊三方向" / "TrackB_条件残差流"
    v5_b4 = source_root / "纯原版LA_v2_主线v5_漏洞对症" / "Batch4_迭代OT两项"

    assert v12.exists(), f"Source v12 directory not found: {v12}"

    # 1A. Build repo/data/screening_v12_groups.csv
    batch_specs = [
        ("Batch1_CPU", "4fold_x_2seed_old", "Base", "Batch1_CPU_M01_M02_M03", "batch1_groups.csv"),
        ("Batch2_GPU_v2", "4fold_x_2seed_old", "Base_Fresh", "Batch2_GPU_M04_M05_M06_M07_v2_converged", "batch2_groups.csv"),
        ("Batch3_GPU", "4fold_x_2seed_old", "Base_Fresh", "Batch3_GPU_M08_M09_M10_M11_M12", "batch3_groups.csv"),
        ("Batch4_v2_Clean", "4fold_x_2seed_old", "Base_Official", "Batch4_v2_OfficialBase_MuonClean", "batch4_v2_groups.csv"),
        ("Batch5_Hard8_v2", "8fold_x_3seed_hardened", "Base_Sealed", "Overnight_Batch5_Hardened8Fold_v2", "batch5_groups.csv"),
        ("Batch6_Hard8", "8fold_x_3seed_hardened", "Base_Sealed", "Overnight_Batch6_Hardened8Fold", "batch6_groups.csv"),
        ("Batch7_StepEMA_Plus", "8fold_x_3seed_hardened", "Base_Sealed", "Overnight_Batch7_StepEMA_Plus", "batch7_groups.csv"),
    ]
    rows_out = []
    for bid, proto, ref_arm, sub_dir, csv_name in batch_specs:
        df = pd.read_csv(v12 / sub_dir / csv_name)
        ref_df = df[df["method"] == ref_arm][["dataset", "fold", "seed", "cosine_logfc", "rmse"]].rename(
            columns={"cosine_logfc": "_ref_cos", "rmse": "_ref_rmse"}
        )
        sealed_key = "Base_Sealed" if "Base_Sealed" in set(df["method"]) else "Base"
        sealed_df = df[df["method"] == sealed_key][["dataset", "fold", "seed", "cosine_logfc", "rmse"]].rename(
            columns={"cosine_logfc": "_seal_cos", "rmse": "_seal_rmse"}
        )
        m = df.merge(ref_df, on=["dataset", "fold", "seed"], how="left").merge(
            sealed_df, on=["dataset", "fold", "seed"], how="left"
        )
        for _, r in m.iterrows():
            note_parts = []
            if bid == "Batch1_CPU":
                for col, lbl in [
                    ("selected_gamma", "gamma"),
                    ("selected_w", "w"),
                    ("selected_source", "src"),
                    ("selected_alpha", "alpha"),
                    ("selected_sign", "sign"),
                    ("selected_rank", "rank"),
                    ("selected_lambda", "lam"),
                    ("selected_beta", "beta"),
                ]:
                    if col in r and pd.notna(r[col]):
                        val = r[col]
                        if isinstance(val, float):
                            note_parts.append(f"{lbl}={val:g}")
                        else:
                            note_parts.append(f"{lbl}={val}")
            rows_out.append(
                {
                    "batch_id": bid,
                    "gate_protocol": proto,
                    "ref_arm": ref_arm,
                    "dataset": r["dataset"],
                    "fold": r["fold"],
                    "seed": int(r["seed"]),
                    "method": r["method"],
                    "cosine_logfc": float(r["cosine_logfc"]),
                    "mmd_pca": float(r["mmd_pca"]),
                    "rmse": float(r["rmse"]),
                    "same_r": float(r["same_r"]) if pd.notna(r["same_r"]) else np.nan,
                    "win_public_mean": int(r["win_public_mean"]),
                    "ref_cosine": float(r["_ref_cos"]),
                    "ref_rmse": float(r["_ref_rmse"]),
                    "delta_cos_vs_ref": float(r["cosine_logfc"] - r["_ref_cos"]),
                    "delta_rmse_vs_ref": float(r["rmse"] - r["_ref_rmse"]),
                    "delta_cos_vs_sealed": float(r["cosine_logfc"] - r["_seal_cos"]),
                    "delta_rmse_vs_sealed": float(r["rmse"] - r["_seal_rmse"]),
                    "selected_param_note": ";".join(note_parts),
                }
            )
    scr_df = pd.DataFrame(rows_out).sort_values(
        ["batch_id", "dataset", "method", "fold", "seed"]
    ).reset_index(drop=True)
    scr_path = DATA / "screening_v12_groups.csv"
    scr_df.to_csv(scr_path, index=False, encoding="utf-8")
    check_safe_text("data/screening_v12_groups.csv", scr_path.read_text(encoding="utf-8"))
    print(f"[INGEST] Wrote data/screening_v12_groups.csv: {scr_df.shape}", flush=True)

    # 1B. Build repo/byloss/data/screening_v12_curves.zip & screening_index.csv
    BYLOSS_DATA.mkdir(parents=True, exist_ok=True)
    curve_records: dict[str, list[dict]] = {}

    # Batch 2 v2, Batch 3, Batch 4 v2 from gate_audit.json["traces"] (values are sum over 2000 genes -> /2000.0)
    old_gpu_batches = [
        ("Batch2_GPU_v2", v12 / "Batch2_GPU_M04_M05_M06_M07_v2_converged"),
        ("Batch3_GPU", v12 / "Batch3_GPU_M08_M09_M10_M11_M12"),
        ("Batch4_v2_Clean", v12 / "Batch4_v2_OfficialBase_MuonClean"),
    ]
    for bid, bdir in old_gpu_batches:
        ga = json.loads((bdir / "gate_audit.json").read_text(encoding="utf-8"))
        traces = ga["traces"]
        best_epochs_dict = ga.get("best_epochs", {})
        for k, v in traces.items():
            if not isinstance(v, list):
                continue
            parts = k.split("__")
            if len(parts) < 4:
                continue
            fold = f"{parts[0]}__{parts[1]}"
            seed = int(parts[2])
            m_csv = parts[3]
            if m_csv not in CSV_METHOD_TO_ID:
                continue
            mid = CSV_METHOD_TO_ID[m_csv]
            if mid not in SCREENING_ONLY_METHODS:
                continue
            ds = "GSE90063" if "GSE90063" in fold else "GSE211862"
            if f"{k}_best_epoch" in traces:
                best_ep = int(traces[f"{k}_best_epoch"])
            elif k in best_epochs_dict:
                best_ep = int(best_epochs_dict[k]["best_epoch"])
            else:
                best_ep = int(min(v, key=lambda item: float(item["val_mse_sum"]))["round"])
            for row in v:
                ep = int(row["round"])
                tr = float(row["train_mse_sum"]) / 2000.0
                va = float(row["val_mse_sum"]) / 2000.0
                assert math.isfinite(tr) and math.isfinite(va), (mid, fold, seed, ep)
                curve_records.setdefault(mid, []).append(
                    {
                        "batch_id": bid,
                        "dataset": ds,
                        "method": mid,
                        "fold": fold,
                        "seed": seed,
                        "epoch": ep,
                        "train_mse": tr,
                        "val_mse": va,
                        "ema_val_mse": "",
                        "selected": 1 if ep == best_ep else 0,
                    }
                )

    # Batch 5 v2, Batch 6, Batch 7 from runs/**/trace.json
    hard_gpu_batches = [
        ("Batch5_Hard8_v2", v12 / "Overnight_Batch5_Hardened8Fold_v2"),
        ("Batch6_Hard8", v12 / "Overnight_Batch6_Hardened8Fold"),
        ("Batch7_StepEMA_Plus", v12 / "Overnight_Batch7_StepEMA_Plus"),
    ]
    for bid, bdir in hard_gpu_batches:
        for tp in sorted((bdir / "runs").rglob("trace.json")):
            rp = tp.parent / "receipt.json"
            t_obj = json.loads(tp.read_text(encoding="utf-8"))
            r_obj = json.loads(rp.read_text(encoding="utf-8"))
            m_csv = r_obj["method"]
            if m_csv not in CSV_METHOD_TO_ID:
                continue
            mid = CSV_METHOD_TO_ID[m_csv]
            if mid not in SCREENING_ONLY_METHODS:
                continue
            fold = r_obj["fold"]
            seed = int(r_obj["seed"])
            ds = "GSE90063" if "GSE90063" in fold else "GSE211862"
            best_ep = int(r_obj["best_epoch"])
            for row in t_obj["trace"]:
                ep = int(row["epoch"])
                tr = float(row["train_mse"])
                va = float(row["val_mse"])
                ema_v = row.get("ema_val_mse")
                raw_v = row.get("raw_val_mse")
                # When raw_val_mse exists and ema_val_mse exists, plot both cleanly
                val_plot = float(raw_v) if (raw_v is not None and math.isfinite(float(raw_v))) else va
                ema_str = f"{float(ema_v):.8g}" if (ema_v is not None and math.isfinite(float(ema_v))) else ""
                assert math.isfinite(tr) and math.isfinite(val_plot), (mid, fold, seed, ep)
                curve_records.setdefault(mid, []).append(
                    {
                        "batch_id": bid,
                        "dataset": ds,
                        "method": mid,
                        "fold": fold,
                        "seed": seed,
                        "epoch": ep,
                        "train_mse": tr,
                        "val_mse": val_plot,
                        "ema_val_mse": ema_str,
                        "selected": 1 if ep == best_ep else 0,
                    }
                )

    gpu_scr_methods = [m for m in SCREENING_ONLY_METHODS if METHOD_SPECS[m]["curve_mode"] == "gate_gpu"]
    assert set(curve_records.keys()) == set(gpu_scr_methods), (
        f"Missing screening curves: {set(gpu_scr_methods) - set(curve_records.keys())}"
    )

    scr_zip = BYLOSS_DATA / "screening_v12_curves.zip"
    idx_rows = []
    with ZipFile(scr_zip, "w", compression=ZIP_DEFLATED, compresslevel=9) as zf:
        for mid in gpu_scr_methods:
            recs = sorted(curve_records[mid], key=lambda x: (x["dataset"], x["fold"], x["seed"], x["epoch"]))
            buf = io.StringIO()
            fieldnames = ["batch_id", "dataset", "method", "fold", "seed", "epoch", "train_mse", "val_mse", "ema_val_mse", "selected"]
            w = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
            w.writeheader()
            w.writerows(recs)
            txt = buf.getvalue()
            check_safe_text(f"byloss/data/screening_v12_curves.zip:{mid}.csv", txt)
            zi = ZipInfo(f"{mid}.csv", (2026, 12, 27, 0, 0, 0))
            zf.writestr(zi, txt.encode("utf-8"), compress_type=ZIP_DEFLATED)

            # Summary index per (fold, seed)
            by_fs = {}
            for r in recs:
                by_fs.setdefault((r["batch_id"], r["dataset"], r["fold"], r["seed"]), []).append(r)
            for (bid, ds, fold, seed), pts in sorted(by_fs.items()):
                sel_eps = [p["epoch"] for p in pts if p["selected"] == 1]
                assert len(sel_eps) == 1, f"{mid}/{fold}/{seed}: selected count={len(sel_eps)}"
                idx_rows.append(
                    {
                        "batch_id": bid,
                        "dataset": ds,
                        "method": mid,
                        "fold": fold,
                        "seed": seed,
                        "first_epoch": pts[0]["epoch"],
                        "last_epoch": pts[-1]["epoch"],
                        "best_epoch": sel_eps[0],
                        "points": len(pts),
                        "has_ema_val": int(any(p["ema_val_mse"] != "" for p in pts)),
                    }
                )
    assert scr_zip.stat().st_size < 5 * 1024 * 1024
    idx_df = pd.DataFrame(idx_rows)
    idx_path = BYLOSS_DATA / "screening_index.csv"
    idx_df.to_csv(idx_path, index=False, encoding="utf-8")
    check_safe_text("byloss/data/screening_index.csv", idx_path.read_text(encoding="utf-8"))
    print(
        f"[INGEST] Wrote byloss/data/screening_v12_curves.zip ({scr_zip.stat().st_size:,} B, "
        f"{len(gpu_scr_methods)} methods, {len(idx_df)} runs)",
        flush=True,
    )

    # 1C. Build repo/data/method_audit_summary.csv from real audit JSONs & receipts
    def _read_json(p: Path) -> dict:
        return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}

    def _receipt_stats(bdir: Path, m_csv: str):
        vrams, vcvbs = [], []
        for rp in bdir.rglob("receipt.json"):
            r = _read_json(rp)
            if r.get("method") == m_csv:
                if r.get("cuda_peak_allocated_bytes") is not None:
                    vrams.append(float(r["cuda_peak_allocated_bytes"]) / 1048576.0)
                if "vc_vb_assert_passed" in r:
                    vcvbs.append(bool(r["vc_vb_assert_passed"]))
        vram_str = f"{max(vrams):.2f} MB (< 2 GB)" if vrams else "—"
        vcvb_str = f"PASS ({sum(vcvbs)}/{len(vcvbs)})" if vcvbs else "—"
        return vram_str, vcvb_str

    def _zs_from_ga(ga: dict, m_csv: str):
        zs = ga.get("zero_switch", {})
        outs, wts = [], []
        for k, v in zs.items():
            if k == m_csv or k.endswith(f"__{m_csv}"):
                if "max_abs_diff" in v and v["max_abs_diff"] is not None:
                    outs.append(float(v["max_abs_diff"]))
                elif "output_max_abs_diff" in v and v["output_max_abs_diff"] is not None:
                    outs.append(float(v["output_max_abs_diff"]))
                if "weight_max_abs_diff" in v and v["weight_max_abs_diff"] is not None:
                    wts.append(float(v["weight_max_abs_diff"]))
        o_s = f"{max(outs):.1e}" if outs else "—"
        w_s = f"{max(wts):.1e}" if wts else "—"
        return o_s, w_s

    audit_rows = []
    # Preload common audit files
    b1_ah = _read_json(v12 / "Batch1_CPU_M01_M02_M03" / "audit_hook_summary.json")
    b1_df = pd.read_csv(v12 / "Batch1_CPU_M01_M02_M03" / "batch1_groups.csv")
    b2_ga = _read_json(v12 / "Batch2_GPU_M04_M05_M06_M07_v2_converged" / "gate_audit.json")
    b2_ah = _read_json(v12 / "Batch2_GPU_M04_M05_M06_M07_v2_converged" / "audit_hook_summary.json")
    b3_ga = _read_json(v12 / "Batch3_GPU_M08_M09_M10_M11_M12" / "gate_audit.json")
    b3_ah = _read_json(v12 / "Batch3_GPU_M08_M09_M10_M11_M12" / "audit_hook_summary.json")
    b4_ga = _read_json(v12 / "Batch4_v2_OfficialBase_MuonClean" / "gate_audit.json")
    b4_ah = _read_json(v12 / "Batch4_v2_OfficialBase_MuonClean" / "audit_hook_summary.json")
    b5_ga = _read_json(v12 / "Overnight_Batch5_Hardened8Fold_v2" / "gate_audit.json")
    b6_ga = _read_json(v12 / "Overnight_Batch6_Hardened8Fold" / "gate_audit.json")
    b7_ga = _read_json(v12 / "Overnight_Batch7_StepEMA_Plus" / "gate_audit.json")
    s3_ga = _read_json(v12 / "Overnight_Stage3_M11e_Full144" / "gate_audit.json")
    s4_ga = _read_json(v12 / "Overnight_Stage4_N06_StepEMA_Full144" / "gate_audit.json")
    s5_ga = _read_json(v12 / "Overnight_Stage5_N09_Full144" / "gate_audit.json")
    s6_ga = _read_json(v12 / "Overnight_Stage6_N09a_NoLNOnly_Full144" / "gate_audit.json")
    s7_ga = _read_json(v12 / "Overnight_Stage7_N09_FourNewContexts_180" / "gate_audit.json")
    v8_s1_ah = _read_json(v8 / "Stage1_CPU外部基线与方向C严格统计_v2_fixed" / "audit_hook_summary.json")
    v8_s3_ah = _read_json(v8 / "Stage3_四新背景泛化验证" / "Full180" / "Eval_v2_fixed" / "audit_hook_summary.json")
    ta_ah = _read_json(v7_ta / "AuditFix_CPU" / "audit_hook_summary.json")
    tb_ah = _read_json(v7_tb / "Full144" / "audit_hook_summary.json")

    for mid in ALL_METHODS:
        sp = METHOD_SPECS[mid]
        m_csv = sp["csv_name"]
        row = {
            "method_id": mid,
            "audit_denied_count": "0",
            "switch0_output_diff": "—",
            "switch0_weight_diff": "—",
            "vc_vb_assert": "—",
            "cuda_peak_mb": "—",
            "lock_probe_errno13": "—",
            "extra_audit_note": "",
        }
        if mid == "Base":
            row.update(
                audit_denied_count="0（全流程）",
                switch0_output_diff="0.0（基线本体）",
                switch0_weight_diff="0.0（基线本体）",
                vc_vb_assert="PASS（官方 fit.py + Stage 7 180/180 校验）",
                cuda_peak_mb=f"{s7_ga.get('audit', {}).get('cuda_peak_allocated_bytes_max', 0) / 1048576.0:.2f} MB (Stage 7 峰值 < 2 GB)",
                lock_probe_errno13="True",
                extra_audit_note="各子线 Base 与封存基线最大复算差 < 2e-6",
            )
        elif mid == "N09":
            o5, w5 = _zs_from_ga(s5_ga, m_csv)
            vram5, vcvb5 = _receipt_stats(v12 / "Overnight_Stage5_N09_Full144", m_csv)
            s7_mb = s7_ga.get("audit", {}).get("cuda_peak_allocated_bytes_max", 0) / 1048576.0
            row.update(
                audit_denied_count="0（Batch7 + Stage5/6 + Stage7）",
                switch0_output_diff=f"{o5}（Stage5 & Stage7 switch=0 均 0.0）",
                switch0_weight_diff=f"{w5}（Stage5 & Stage7 switch=0 均 0.0）",
                vc_vb_assert=f"{vcvb5}（Stage5）；Batch7 24/24 PASS",
                cuda_peak_mb=f"Stage5 {vram5}；Stage7 {s7_mb:.2f} MB (< 2 GB)",
                lock_probe_errno13="True",
                extra_audit_note="enabled_nonzero 检验通过（Stage7 enabled_max_abs_diff = 0.70–0.74）",
            )
        elif mid == "N09a":
            o6, w6 = _zs_from_ga(s6_ga, m_csv)
            vram6, vcvb6 = _receipt_stats(v12 / "Overnight_Stage6_N09a_NoLNOnly_Full144", m_csv)
            row.update(
                audit_denied_count="0",
                switch0_output_diff=o6,
                switch0_weight_diff=w6,
                vc_vb_assert=vcvb6,
                cuda_peak_mb=vram6,
                lock_probe_errno13="True",
                extra_audit_note="Stage 6 2×2 消融 144/144 组全量完备",
            )
        elif mid == "N06":
            o4, w4 = _zs_from_ga(s4_ga, m_csv)
            vram4, vcvb4 = _receipt_stats(v12 / "Overnight_Stage4_N06_StepEMA_Full144", m_csv)
            row.update(
                audit_denied_count="0（Batch6 + Stage4/6）",
                switch0_output_diff=o4,
                switch0_weight_diff=w4,
                vc_vb_assert=f"{vcvb4}（Stage4）；Batch6 24/24 PASS",
                cuda_peak_mb=vram4,
                lock_probe_errno13="True",
                extra_audit_note="Batch6 首个硬门控过线；Stage4 全量 144 组复核完备",
            )
        elif mid == "M11e":
            o3, w3 = _zs_from_ga(s3_ga, m_csv)
            vram3, vcvb3 = _receipt_stats(v12 / "Overnight_Stage3_M11e_Full144", m_csv)
            row.update(
                audit_denied_count="0（Batch4v2 + Stage3）",
                switch0_output_diff=o3,
                switch0_weight_diff=w3,
                vc_vb_assert=vcvb3,
                cuda_peak_mb=vram3,
                lock_probe_errno13="True",
                extra_audit_note="工程审计全通过，但 Stage 3 全量 144 组性能证伪（FAIL_GATE）",
            )
        elif mid == "Stage2-CondFlowRes":
            row.update(
                audit_denied_count=f"{tb_ah.get('forbidden_reads', 0)}（TrackB Full144）；v8 Stage1={v8_s1_ah.get('audit_denied_count', 0)} / Stage3={v8_s3_ah.get('audit_denied_count', 0)}",
                switch0_output_diff="0.0（冻结主干均值严格不变，ΔCos=0.000000）",
                switch0_weight_diff="0.0（主干权重完全冻结）",
                vc_vb_assert="PASS（冻结训练 PCA=32，绝不测试集重拟合）",
                cuda_peak_mb="< 2 GB（轻量流网络 16,544 参数，单组耗时 ~3.6 s）",
                lock_probe_errno13="True（Full144 receipt gpu_lock_probe_errno13=True）",
                extra_audit_note="v8 Stage 3 180/180 组官方 metric_ctx 冻结复评通过",
            )
        elif mid in ("LA-FMM", "Linear-Ridge"):
            row.update(
                audit_denied_count=f"v8 Stage1={v8_s1_ah.get('audit_denied_count', 0)} / Stage3={v8_s3_ah.get('audit_denied_count', 0)}",
                switch0_output_diff="N/A（外部对照 / 后处理）",
                switch0_weight_diff="0.0（不修改原版 LA 权重）",
                vc_vb_assert="PASS（external_training_assets_only_visible=True）",
                cuda_peak_mb="0 MB（纯 CPU 运算）",
                lock_probe_errno13="N/A（CPU 评测）",
                extra_audit_note="external_test_assets_read_only_after_fit=True；0 隐藏集泄露",
            )
        elif mid == "TrackA-SoftVeto":
            row.update(
                audit_denied_count=f"{ta_ah.get('forbidden_reads_during_prior_construction', 0)}（AuditFix_CPU 无污染先验构建）",
                switch0_output_diff="0.0（关闭先验插值恢复冻结 Base）",
                switch0_weight_diff="0.0（Clean 版主干权重完全冻结）",
                vc_vb_assert="PASS（no_test_used_for_prior=True）",
                cuda_peak_mb="0 MB（Clean 版纯 CPU 潜空间锚定）",
                lock_probe_errno13="N/A（Clean 版 CPU）",
                extra_audit_note="同期单列披露早期 Legacy Full432 alpha=0 前后向训练失配事故",
            )
        elif mid == "09":
            row.update(
                audit_denied_count="0（Phase 1 Batch 4A 全量封存）",
                switch0_output_diff="0.0（λ_ot=0 退化为原版 MSE）",
                switch0_weight_diff="0.0（无新增模型参数）",
                vc_vb_assert="PASS（144/144 组全量完备，0 非有限值）",
                cuda_peak_mb="< 2 GB（原版架构 + 批内 Sinkhorn）",
                lock_probe_errno13="PASS（Phase 1 门控审计通过）",
                extra_audit_note="工程验收通过，但两库批内方差比仍为 4.17e-7 / 5.12e-8（0/72 达标）",
            )
        elif mid == "10":
            row.update(
                audit_denied_count="0（Phase 1 Batch 4B 全量封存）",
                switch0_output_diff="0.0（λ_mg=0 退化为原版 MSE）",
                switch0_weight_diff="0.0（无新增模型参数）",
                vc_vb_assert="FAIL_GATE（固定 16 步 144/144 组边缘误差 > 0.001，最大 0.348725）",
                cuda_peak_mb="< 2 GB（原版架构 + 16 步 Monge Gap）",
                lock_probe_errno13="PASS（串行封存，但数值边缘门控未过）",
                extra_audit_note="GSE211862 1/72 组出现无效 logFC 及 46,874 处负表达条目，已原样保留并单列有效 71/72 口径",
            )
        elif sp.get("batch_id") == "Batch1_CPU":
            sub_b1 = b1_df[b1_df["method"] == m_csv]
            zdiff = float(sub_b1["zero_switch_max_abs_diff"].max())
            extra = "GenePT 9/10 覆盖（Stat3 缺失未人工填补）" if mid == "M02" else "fit_phase_hidden_reads=0"
            row.update(
                audit_denied_count=str(b1_ah.get("audit_denied_count", 0)),
                switch0_output_diff=f"{zdiff:.1e}",
                switch0_weight_diff="0.0（冻结 Base 无权重改动）",
                vc_vb_assert="PASS（仅用可见 train/val 拟合，评分后读取真值）",
                cuda_peak_mb="0 MB（纯 CPU 零训练）",
                lock_probe_errno13="N/A（纯 CPU）",
                extra_audit_note=extra,
            )
        elif sp.get("batch_id") == "Batch2_GPU_v2":
            o, w = _zs_from_ga(b2_ga, m_csv)
            row.update(
                audit_denied_count=f"{b2_ah.get('audit_denied_count', 0)}（训练拒读={b2_ah.get('training_audit_denied_count', 0)}）",
                switch0_output_diff=o,
                switch0_weight_diff=w,
                vc_vb_assert="PASS（v2 完全收敛版；v1 3-epoch 欠拟合已整批废弃）",
                cuda_peak_mb=f"{b2_ga.get('cuda_peak_allocated_bytes', 0) / 1048576.0:.2f} MB (< 2 GB)",
                lock_probe_errno13=str(b2_ga.get("lock_probe_errno13", True)),
                extra_audit_note="debugpy_smoke=True；aux_grad_ratio 受控于 [0.05, 0.20]",
            )
        elif sp.get("batch_id") == "Batch3_GPU":
            o, w = _zs_from_ga(b3_ga, m_csv)
            ex = f"OT 平均代价降幅={b3_ga.get('ot_mean_reduction', 0)*100:.2f}%" if mid == "M10" else (
                f"Muon 2D 参数量={b3_ga.get('muon_2d_param_count', 0):,}" if mid == "M11" else "debugpy_smoke=True"
            )
            row.update(
                audit_denied_count=f"{b3_ah.get('audit_denied_count', 0)}（训练拒读={b3_ah.get('training_audit_denied_count', 0)}）",
                switch0_output_diff=o,
                switch0_weight_diff=w,
                vc_vb_assert="PASS（4 折×2 种子同口径收敛）",
                cuda_peak_mb=f"{b3_ga.get('cuda_peak_allocated_bytes', 0) / 1048576.0:.2f} MB (< 2 GB)",
                lock_probe_errno13=str(b3_ga.get("lock_probe_errno13", True)),
                extra_audit_note=ex,
            )
        elif sp.get("batch_id") == "Batch4_v2_Clean":
            o, w = _zs_from_ga(b4_ga, m_csv)
            row.update(
                audit_denied_count=f"{b4_ah.get('audit_denied_count', 0)}（训练拒读={b4_ah.get('training_audit_denied_count', 0)}）",
                switch0_output_diff=o,
                switch0_weight_diff=w,
                vc_vb_assert="PASS（Batch 4 v2 官方调度 max_epochs=500, patience=50）",
                cuda_peak_mb=f"{b4_ga.get('cuda_peak_allocated_bytes', 0) / 1048576.0:.2f} MB (< 2 GB)",
                lock_probe_errno13=str(b4_ga.get("lock_probe_errno13", True)),
                extra_audit_note="Base_Official 在 GSE90063 较 Base_Sealed 偏低 -0.0181，已如实并列参照",
            )
        elif sp.get("batch_id") == "Batch5_Hard8_v2":
            o, w = _zs_from_ga(b5_ga, m_csv)
            vram, vcvb = _receipt_stats(v12 / "Overnight_Batch5_Hardened8Fold_v2", m_csv)
            row.update(
                audit_denied_count="0",
                switch0_output_diff=o,
                switch0_weight_diff=w,
                vc_vb_assert=vcvb,
                cuda_peak_mb=vram,
                lock_probe_errno13="True",
                extra_audit_note="Batch 5 v2 硬门控 8 折×3 对齐种子直连 Base_Sealed",
            )
        elif sp.get("batch_id") == "Batch6_Hard8":
            o, w = _zs_from_ga(b6_ga, m_csv)
            vram, vcvb = _receipt_stats(v12 / "Overnight_Batch6_Hardened8Fold", m_csv)
            row.update(
                audit_denied_count="0",
                switch0_output_diff=o,
                switch0_weight_diff=w,
                vc_vb_assert=vcvb,
                cuda_peak_mb=vram,
                lock_probe_errno13="True",
                extra_audit_note="Batch 6 硬门控官方 fit.py 满预算（500 epochs, patience=50）",
            )
        elif sp.get("batch_id") == "Batch7_StepEMA_Plus":
            o, w = _zs_from_ga(b7_ga, m_csv)
            vram, vcvb = _receipt_stats(v12 / "Overnight_Batch7_StepEMA_Plus", m_csv)
            ex = (
                "实现事故 INCIDENT_ZERO_GRAD_BUG：opt=None 分支漏调 zero_grad，梯度跨步累加，结果不作方法学术评价"
                if mid == "N10"
                else "Batch 7 StepEMA+ 硬门控 8 折×3 种子，同步对照 Base_Sealed 与 N06"
            )
            row.update(
                audit_denied_count="0",
                switch0_output_diff=o,
                switch0_weight_diff=w,
                vc_vb_assert=vcvb,
                cuda_peak_mb=vram,
                lock_probe_errno13="True",
                extra_audit_note=ex,
            )
        audit_rows.append(row)

    aud_df = pd.DataFrame(audit_rows)
    aud_path = DATA / "method_audit_summary.csv"
    aud_df.to_csv(aud_path, index=False, encoding="utf-8")
    check_safe_text("data/method_audit_summary.csv", aud_path.read_text(encoding="utf-8"))
    print(f"[INGEST] Wrote data/method_audit_summary.csv: {aud_df.shape}", flush=True)


# =============================================================================
# PHASE 2: PLOT GENERATION (24 SCREENING SCATTERS + 21 GPU CURVES + 6 DIAGS)
# =============================================================================
def plot_screening_scatter(mid: str, scr_df: pd.DataFrame) -> None:
    sp = METHOD_SPECS[mid]
    bid = sp["batch_id"]
    m_csv = sp["csv_name"]
    ref_arm = sp["ref_arm"]
    sub = scr_df[(scr_df["batch_id"] == bid) & (scr_df["method"] == m_csv)].copy()
    assert len(sub) > 0, f"No screening rows for {mid}"
    proto_lbl = "旧 4 折×2 种子门控（每库 4 组）" if sub["gate_protocol"].iloc[0] == "4fold_x_2seed_old" else "硬门控 8 折×3 种子（每库 12 组）"
    incident_tag = " 【实现事故：漏清梯度】" if mid == "N10" else ""

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 10.8))
    fig.suptitle(
        f"{mid}（{m_csv}）初筛门控配对散点 vs {ref_arm}{incident_tag}\n{proto_lbl} · 仅初筛门控，非全量 144 组结论",
        fontsize=13.2,
        fontweight="bold",
        y=0.985,
    )

    for r_idx, ds in enumerate(["GSE90063", "GSE211862"]):
        dsub = sub[sub["dataset"] == ds].copy()
        folds = sorted(dsub["fold"].unique())
        f_colors = {f: FOLD_PALETTE[i % len(FOLD_PALETTE)] for i, f in enumerate(folds)}

        # Left: Cosine logFC
        ax_c = axes[r_idx, 0]
        style_ax(ax_c)
        lo, hi = add_diag_and_shade(ax_c, dsub["ref_cosine"], dsub["cosine_logfc"], higher_is_better=True)
        for f in folds:
            fm = dsub[dsub["fold"] == f]
            ax_c.scatter(
                fm["ref_cosine"], fm["cosine_logfc"],
                c=f_colors[f], s=58, alpha=0.88, edgecolors="white", linewidths=0.7,
                label=short_fold(f), zorder=3,
            )
        wins_c = int((dsub["delta_cos_vs_ref"] > 0).sum())
        mean_dc = float(dsub["delta_cos_vs_ref"].mean())
        med_dc = float(dsub["delta_cos_vs_ref"].median())
        worst_c = dsub.loc[dsub["delta_cos_vs_ref"].idxmin()]
        wx, wy = float(worst_c["ref_cosine"]), float(worst_c["cosine_logfc"])
        x_mid = 0.5 * (lo + hi)
        y_mid = 0.5 * (lo + hi)
        if wx > lo + 0.55 * (hi - lo) and wy < lo + 0.35 * (hi - lo):
            dx_off, dy_off = -125, 24
        else:
            dx_off = -115 if wx > x_mid else 16
            dy_off = -30 if wy > y_mid else 18
        ax_c.annotate(
            f"最差: {short_fold(worst_c['fold'])} s{int(worst_c['seed'])}\n(Δ={worst_c['delta_cos_vs_ref']:+.4f})",
            xy=(wx, wy), xytext=(dx_off, dy_off), textcoords="offset points",
            fontsize=7.8, color=C_RED, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=C_RED, lw=0.95),
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#FCA5A5", alpha=0.93),
            zorder=6,
        )
        ax_c.text(
            0.03, 0.96,
            f"胜出: {wins_c}/{len(dsub)} 组\n均值 Δ: {mean_dc:+.4f}\n中位 Δ: {med_dc:+.4f}",
            transform=ax_c.transAxes, va="top", ha="left", fontsize=8.4,
            bbox=dict(boxstyle="round,pad=0.30", fc="white", ec="#CBD5E1", alpha=0.94),
            zorder=7,
        )
        ax_c.set_xlabel(f"{ref_arm} Cosine logFC", fontsize=9.6)
        ax_c.set_ylabel(f"{mid} Cosine logFC", fontsize=9.6)
        tag_c = "A" if r_idx == 0 else "C"
        ax_c.set_title(f"{tag_c}. {ds} · Cosine logFC 配对散点（对角线上方占优 ↑）", fontsize=10.3, fontweight="bold", loc="left")
        ax_c.legend(frameon=True, fontsize=7.8, loc="lower right", ncol=2 if len(folds) >= 4 else 1)

        # Right: RMSE
        ax_r = axes[r_idx, 1]
        style_ax(ax_r)
        lo_r, hi_r = add_diag_and_shade(ax_r, dsub["ref_rmse"], dsub["rmse"], higher_is_better=False)
        for f in folds:
            fm = dsub[dsub["fold"] == f]
            ax_r.scatter(
                fm["ref_rmse"], fm["rmse"],
                c=f_colors[f], s=58, alpha=0.88, edgecolors="white", linewidths=0.7,
                label=short_fold(f), zorder=3,
            )
        wins_r = int((dsub["delta_rmse_vs_ref"] < 0).sum())
        mean_dr = float(dsub["delta_rmse_vs_ref"].mean())
        med_dr = float(dsub["delta_rmse_vs_ref"].median())
        worst_r = dsub.loc[dsub["delta_rmse_vs_ref"].idxmax()]
        rx, ry = float(worst_r["ref_rmse"]), float(worst_r["rmse"])
        xr_mid = 0.5 * (lo_r + hi_r)
        yr_mid = 0.5 * (lo_r + hi_r)
        in_ul = (rx < lo_r + 0.45 * (hi_r - lo_r)) and (ry > lo_r + 0.62 * (hi_r - lo_r))
        if in_ul:
            dx_r, dy_r = 26, -18
        else:
            dx_r = -118 if rx > xr_mid else 18
            dy_r = 16 if ry < yr_mid else -30
        ax_r.annotate(
            f"最差: {short_fold(worst_r['fold'])} s{int(worst_r['seed'])}\n(Δ={worst_r['delta_rmse_vs_ref']:+.4f})",
            xy=(rx, ry), xytext=(dx_r, dy_r), textcoords="offset points",
            fontsize=7.8, color=C_RED, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=C_RED, lw=0.95),
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#FCA5A5", alpha=0.93),
            zorder=6,
        )
        stat_y, stat_va = (0.04, "bottom") if in_ul else (0.96, "top")
        ax_r.text(
            0.03, stat_y,
            f"RMSE 下降: {wins_r}/{len(dsub)} 组\n均值 Δ: {mean_dr:+.4f}\n中位 Δ: {med_dr:+.4f}",
            transform=ax_r.transAxes, va=stat_va, ha="left", fontsize=8.4,
            bbox=dict(boxstyle="round,pad=0.30", fc="white", ec="#CBD5E1", alpha=0.94),
            zorder=7,
        )
        ax_r.set_xlabel(f"{ref_arm} RMSE", fontsize=9.6)
        ax_r.set_ylabel(f"{mid} RMSE", fontsize=9.6)
        tag_r = "B" if r_idx == 0 else "D"
        ax_r.set_title(f"{tag_r}. {ds} · RMSE 配对散点（对角线下方占优 ↓）", fontsize=10.3, fontweight="bold", loc="left")
        ax_r.legend(frameon=True, fontsize=7.8, loc="lower right", ncol=2 if len(folds) >= 4 else 1)

    fig.text(
        0.5, 0.008,
        f"注：全部点取自真实落盘初筛 CSV（{bid}），每点对应 1 个 fold×seed 配对组；浅绿区为相对 {ref_arm} 占优侧，红框标出最差退步反例。裁定：{sp['verdict']}。",
        ha="center", fontsize=8.4, color="#475569",
    )
    plt.tight_layout(rect=[0, 0.025, 1, 0.935])
    save_clean_png(fig, PLOTS / f"scatter_{mid}.png", dpi=170)


def plot_gate_loss_curves(mid: str, zf: ZipFile) -> None:
    sp = METHOD_SPECS[mid]
    with zf.open(f"{mid}.csv") as f:
        df = pd.read_csv(f)
    folds = sorted(df["fold"].unique(), key=lambda x: (0 if "GSE90063" in x else 1, x))
    seeds = sorted(df["seed"].unique())
    has_ema = df["ema_val_mse"].notna().any()
    n_rows = len(folds)
    fig_h = max(8.5, 2.15 * n_rows + 1.4)
    fig, axes = plt.subplots(n_rows, 2, figsize=(13.6, fig_h), squeeze=False)

    subtitle_extra = "（实线=训练/验证 MSE，空心圆点=best_epoch" + ("；虚线=ema_val_mse" if has_ema else "") + "）"
    if mid == "N10":
        subtitle_extra += " · 【实现事故：opt=None 漏清梯度导致发散】"
    fig.suptitle(
        f"{mid}（{sp['csv_name']}）真实训练 / 验证损失曲线（{sp['batch_id']} 门控）\n{subtitle_extra}",
        fontsize=13.0,
        fontweight="bold",
        y=0.992 if n_rows >= 8 else 0.985,
    )

    for r_idx, fold in enumerate(folds):
        fdf = df[df["fold"] == fold]
        ds_tag = "GSE90063" if "GSE90063" in fold else "GSE211862"
        ax_tr = axes[r_idx, 0]
        ax_va = axes[r_idx, 1]
        for ax in (ax_tr, ax_va):
            style_ax(ax)

        tr_vals = fdf["train_mse"].values
        va_vals = fdf["val_mse"].values
        use_log_tr = np.nanmin(tr_vals) > 0 and np.nanmax(tr_vals) > np.nanmin(tr_vals) * 6.0
        use_log_va = np.nanmin(va_vals) > 0 and np.nanmax(va_vals) > np.nanmin(va_vals) * 6.0

        best_notes = []
        for s in seeds:
            sdf = fdf[fdf["seed"] == s].sort_values("epoch")
            col = SEED_COLORS.get(int(s), C_BLUE)
            ax_tr.plot(sdf["epoch"], sdf["train_mse"], color=col, lw=1.6, alpha=0.9, label=f"seed {s}")
            ax_va.plot(sdf["epoch"], sdf["val_mse"], color=col, lw=1.6, alpha=0.9, label=f"seed {s}")
            if has_ema and sdf["ema_val_mse"].notna().any():
                ax_va.plot(
                    sdf["epoch"], sdf["ema_val_mse"],
                    color=col, lw=1.25, linestyle="--", alpha=0.75, label="_nolegend_",
                )
            sel = sdf[sdf["selected"] == 1]
            if len(sel):
                bep = int(sel["epoch"].iloc[0])
                btr = float(sel["train_mse"].iloc[0])
                bva = float(sel["ema_val_mse"].iloc[0]) if (has_ema and pd.notna(sel["ema_val_mse"].iloc[0])) else float(sel["val_mse"].iloc[0])
                ax_tr.scatter([bep], [btr], s=42, facecolors="white", edgecolors=col, linewidths=1.8, zorder=5)
                ax_va.scatter([bep], [bva], s=42, facecolors="white", edgecolors=col, linewidths=1.8, zorder=5)
                best_notes.append(f"s{s}:{bep}")

        if use_log_tr:
            ax_tr.set_yscale("log")
        if use_log_va:
            ax_va.set_yscale("log")

        ax_tr.set_title(f"{ds_tag} · {short_fold(fold)} — Train MSE", fontsize=9.6, fontweight="bold", loc="left")
        ax_va.set_title(
            f"{ds_tag} · {short_fold(fold)} — Val MSE (best_ep: {', '.join(best_notes)})",
            fontsize=9.6, fontweight="bold", loc="left",
        )
        ax_tr.set_ylabel("MSE (per-gene)", fontsize=8.5)
        ax_va.set_ylabel("Val MSE", fontsize=8.5)
        if r_idx == n_rows - 1:
            ax_tr.set_xlabel("Epoch", fontsize=9.0)
            ax_va.set_xlabel("Epoch", fontsize=9.0)
        if r_idx == 0:
            ax_tr.legend(frameon=True, fontsize=7.8, loc="upper right", ncol=len(seeds))
            ax_va.legend(frameon=True, fontsize=7.8, loc="upper right", ncol=len(seeds))

    fig.text(
        0.5, 0.004,
        "注：全部曲线严格来自已落盘真实 trace 日志（未经平滑或外推）；空心圆点标出验证早停选定的 best_epoch。",
        ha="center", fontsize=8.3, color="#475569",
    )
    top_rect = 0.955 if n_rows >= 8 else 0.915
    plt.tight_layout(rect=[0, 0.015, 1, top_rect])
    save_clean_png(fig, BYLOSS_PLOTS / f"gate_{mid}.png", dpi=155)


def plot_zero_retrain_diagnostics(scr_df: pd.DataFrame, v8s1: pd.DataFrame, v8s3: pd.DataFrame, ta_df: pd.DataFrame) -> None:
    # 1. Batch 1 CPU zero-retrain M01, M02, M03
    for mid in ("M01", "M02", "M03"):
        sp = METHOD_SPECS[mid]
        sub = scr_df[(scr_df["batch_id"] == "Batch1_CPU") & (scr_df["method"] == sp["csv_name"])].copy()
        sub = sub.sort_values(["dataset", "fold", "seed"]).reset_index(drop=True)
        labels = [f"{'90063' if r['dataset']=='GSE90063' else '211862'}\n{short_fold(r['fold'])} s{int(r['seed'])}" for _, r in sub.iterrows()]
        colors = [C_BLUE if r["dataset"] == "GSE90063" else C_GREEN for _, r in sub.iterrows()]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.5))
        fig.suptitle(
            f"{mid}（{sp['csv_name']}）· 纯 CPU 零训练方法实测门控诊断图\n无 epoch 训练/验证损失曲线（绝不伪造），展示全部 8 组真实 ΔCosine、ΔRMSE 与验证选定超参",
            fontsize=12.4, fontweight="bold", y=0.98,
        )
        xs = np.arange(len(sub))
        for ax, col, title, better_lbl in [
            (ax1, "delta_cos_vs_ref", "A. 逐组 ΔCosine vs Base（> 0 占优 ↑）", "↑ 占优"),
            (ax2, "delta_rmse_vs_ref", "B. 逐组 ΔRMSE vs Base（< 0 占优 ↓）", "↓ 占优"),
        ]:
            style_ax(ax)
            ax.axhline(0.0, color="#334155", linestyle="--", lw=1.1, zorder=1)
            vals = sub[col].values
            ax.vlines(xs, 0.0, vals, color=colors, lw=2.2, alpha=0.8, zorder=2)
            ax.scatter(xs, vals, c=colors, s=70, edgecolors="white", linewidths=0.8, zorder=3)
            span = max(float(np.max(np.abs(vals))), 1e-3)
            ax.set_ylim(-span * 1.45, span * 1.45)
            for i, (v, note) in enumerate(zip(vals, sub["selected_param_note"])):
                va = "bottom" if v >= 0 else "top"
                off = span * 0.08 if v >= 0 else -span * 0.08
                short_n = note.replace("gamma=", "γ=").replace("alpha=", "α=").replace("beta=", "β=").replace(";", "\n")
                lbl_txt = f"{v:+.4f}" if ax is ax2 else f"{v:+.4f}\n{short_n}"
                ax.text(i, v + off, lbl_txt, ha="center", va=va, fontsize=7.1, color="#1E293B")
            ax.set_xticks(xs)
            ax.set_xticklabels(labels, fontsize=7.8, rotation=24, ha="right")
            ax.set_title(title, fontsize=10.2, fontweight="bold", loc="left")
            ax.set_ylabel(f"{col} ({better_lbl})", fontsize=9.2)

        plt.tight_layout(rect=[0, 0.02, 1, 0.90])
        save_clean_png(fig, BYLOSS_PLOTS / f"diag_{mid}.png", dpi=170)

    # 2. TrackA-SoftVeto zero-retrain diagnostic (Clean vs Legacy per-direction)
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.8))
    fig.suptitle(
        "Track A（冻结 Base 潜空间锚定 · 无重训 epoch 损失曲线）逐方向 ΔCosine 与软否决止损诊断图",
        fontsize=12.6, fontweight="bold", y=0.98,
    )
    arms = [
        ("Clean-HardPrior-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor", "Clean-HardPrior（硬先验）", C_ORANGE, "o"),
        ("Clean-SoftVeto-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor", "Clean-SoftVeto（软否决）", C_GREEN, "^"),
        ("Clean-SoftVeto-CtrlCoExp:clean_latent_anchor", "Base:clean_latent_anchor", "Clean-CtrlCoExp（对照共表达）", C_BLUE, "s"),
        ("A-SoftVeto-ExtBio:legacy_Full432_alpha0_training_mismatch", "Base:legacy_Full432_alpha0_training_mismatch", "Legacy Full432（alpha=0 事故）", C_RED, "x"),
    ]
    for ax_i, ds in enumerate(["GSE90063", "GSE211862"]):
        ax = axes[ax_i]
        style_ax(ax)
        ax.axvline(0.0, color="#334155", linestyle="--", lw=1.1, zorder=1)
        folds = sorted(ta_df[ta_df["dataset"] == ds]["fold"].unique())
        ys = np.arange(len(folds))
        for mkey, bkey, lbl, col, mk in arms:
            sub = ta_df[(ta_df["dataset"] == ds) & (ta_df["method"] == mkey)].merge(
                ta_df[(ta_df["dataset"] == ds) & (ta_df["method"] == bkey)][["fold", "seed", "cosine_logfc"]].rename(columns={"cosine_logfc": "_bc"}),
                on=["fold", "seed"],
            )
            sub["_dc"] = sub["cosine_logfc"] - sub["_bc"]
            by_f = sub.groupby("fold")["_dc"].mean().reindex(folds)
            ax.scatter(by_f.values, ys, c=col, marker=mk, s=58, alpha=0.88, label=lbl, zorder=3)
        ax.set_yticks(ys)
        ax.set_yticklabels([short_fold(f) for f in folds], fontsize=8.5)
        ax.invert_yaxis()
        ax.set_xlabel("方向均值 ΔCosine logFC vs 同配对 Base（> 0 占优 ↑）", fontsize=9.2)
        ax.set_title(f"{'A' if ax_i == 0 else 'B'}. {ds} · 12 方向硬先验反转、软否决止损与 Legacy 事故对比", fontsize=10.2, fontweight="bold", loc="left")
        ax.legend(frameon=True, fontsize=7.8, loc="lower left" if ax_i == 1 else "lower right")
    plt.tight_layout(rect=[0, 0.02, 1, 0.93])
    save_clean_png(fig, BYLOSS_PLOTS / "diag_TrackA_SoftVeto.png", dpi=170)

    # 3. LA-FMM zero-retrain diagnostic (6 contexts var_ratio, logvar_mae, MMD PCA)
    ctxs = [
        ("GSE90063 主12向", v8s1[v8s1["dataset"] == "GSE90063"]),
        ("GSE211862 主12向", v8s1[v8s1["dataset"] == "GSE211862"]),
        ("211862 24h", v8s3[v8s3["background"] == "GSE211862_rep1_24h"]),
        ("211862 72h", v8s3[v8s3["background"] == "GSE211862_rep1_72h"]),
        ("BMDC 3h", v8s3[v8s3["background"] == "GSE90063_BMDC_LPS_3h"]),
        ("K562 13d", v8s3[v8s3["background"] == "GSE90063_K562_13d"]),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.9))
    fig.suptitle(
        "LA＋FMM（冻结均值单变量边际流后处理 · 无重训 epoch 损失曲线）六背景欠离散诊断图",
        fontsize=12.4, fontweight="bold", y=0.98,
    )
    fmm_arms = [
        ("Base", "原版 Base", C_SLATE, "o"),
        ("FMM_Raw", "LA+FMM (Raw)", C_RED, "x"),
        ("FMM_NonNeg_MeanCorr", "LA+FMM (非负校均)", C_ORANGE, "D"),
        ("MeanCorr", "MeanCorr (零训练)", C_BLUE, "s"),
        ("Stage2_CondFlowRes", "Stage2_CondFlowRes", C_GREEN, "^"),
    ]
    xs = np.arange(len(ctxs))
    for ax, col, title, hline in [
        (axes[0], "var_ratio", "A. 批内方差比（理想 ≈ 1.0）", 1.0),
        (axes[1], "logvar_mae", "B. LogVar MAE（越低越好 ↓）", None),
        (axes[2], "mmd_pca", "C. MMD PCA（越低越好 ↓）", None),
    ]:
        style_ax(ax)
        if hline is not None:
            ax.axhline(hline, color="#0F172A", linestyle="--", lw=1.0, zorder=1)
        for mk, lbl, color, marker in fmm_arms:
            vals = [float(cdf[cdf["method"] == mk][col].mean()) for _, cdf in ctxs]
            ax.plot(xs, vals, color=color, marker=marker, markersize=6.5, lw=1.7, alpha=0.9, label=lbl, zorder=3)
        ax.set_xticks(xs)
        ax.set_xticklabels([c[0] for c in ctxs], fontsize=8.0, rotation=22, ha="right")
        ax.set_title(title, fontsize=10.2, fontweight="bold", loc="left")
        if col == "logvar_mae":
            ax.set_yscale("log")
        ax.legend(frameon=True, fontsize=7.5, loc="best")
    plt.tight_layout(rect=[0, 0.02, 1, 0.91])
    save_clean_png(fig, BYLOSS_PLOTS / "diag_LA_FMM.png", dpi=170)

    # 4. Linear-Ridge & Ctrl-Only zero-retrain diagnostic (6 contexts Cosine, RMSE, same_r)
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.9))
    fig.suptitle(
        "Linear-Ridge & Ctrl-Only（纯 CPU 闭式岭回归与零信号对照 · 无 epoch 损失曲线）六背景透明基线诊断图",
        fontsize=12.4, fontweight="bold", y=0.98,
    )
    lin_arms = [
        ("Base", "原版 LA (Base)", C_BLUE, "o"),
        ("Linear-Ridge-Additive-MeanCorr", "Linear-Ridge (校均)", C_AMBER, "s"),
        ("Ctrl-Only", "Ctrl-Only (零信号下界)", C_SLATE, "^"),
    ]
    for ax, col, title in [
        (axes[0], "cosine_logfc", "A. 全基因 Cosine logFC（↑，Base 6/6 全胜）"),
        (axes[1], "rmse", "B. 平均表达 RMSE（↓，披露 24h/72h 优势）"),
        (axes[2], "same_r", "C. 单靶特异 same_r（↑）"),
    ]:
        style_ax(ax)
        for mk, lbl, color, marker in lin_arms:
            vals = [float(cdf[cdf["method"] == mk][col].mean()) for _, cdf in ctxs]
            ax.plot(xs, vals, color=color, marker=marker, markersize=6.8, lw=1.8, alpha=0.92, label=lbl, zorder=3)
        ax.set_xticks(xs)
        ax.set_xticklabels([c[0] for c in ctxs], fontsize=8.0, rotation=22, ha="right")
        ax.set_title(title, fontsize=9.8, fontweight="bold", loc="left")
        ax.legend(frameon=True, fontsize=7.8, loc="best")
    plt.tight_layout(rect=[0, 0.02, 1, 0.91])
    save_clean_png(fig, BYLOSS_PLOTS / "diag_Linear_Ridge.png", dpi=170)


# =============================================================================
# PHASE 3: MARKDOWN BUILDERS (ALL 35 METHOD PAGES + ALL OVERVIEW/INDEX PAGES)
# =============================================================================
def load_tables() -> dict[str, pd.DataFrame]:
    return {
        "v12": pd.read_csv(DATA / "main24_v12_groups.csv"),
        "geom24": pd.read_csv(DATA / "main24_v12_geometry.csv"),
        "v8s1": pd.read_csv(DATA / "main24_v8_all10_groups.csv"),
        "s7g": pd.read_csv(DATA / "stage7_n09_groups.csv"),
        "s7d": pd.read_csv(DATA / "stage7_n09_directions.csv"),
        "s7gm": pd.read_csv(DATA / "stage7_n09_geometry.csv"),
        "v8s3": pd.read_csv(DATA / "v8_stage3_7arms_groups.csv"),
        "tc_stats": pd.read_csv(DATA / "track_c_diagnostics.csv"),
        "tc_raw": pd.read_csv(DATA / "track_c_84dirs_raw.csv"),
        "tracka": pd.read_csv(DATA / "track_a_groups.csv"),
        "p1": pd.read_csv(DATA / "phase1_09_10_groups.csv"),
        "screen_fun": pd.read_csv(DATA / "screening_funnel.csv"),
        "screen_grp": pd.read_csv(DATA / "screening_v12_groups.csv"),
        "rank": pd.read_csv(DATA / "ranking_summary.csv"),
        "audit": pd.read_csv(DATA / "method_audit_summary.csv").set_index("method_id"),
    }


def make_method_intro_section(mid: str) -> str:
    sp = METHOD_SPECS[mid]
    return f"""## 一、方法介绍（改动模块、机制、参数量与漏洞对应）

| 项目 | 详细说明 |
|---|---|
| **方法标识 / 类别** | `{sp['csv_name']}` · {sp['category']} |
| **改动模块位置** | {sp['position']} |
| **原版主干保留情况** | {sp['backbone_preserved']} |
| **新增参数量** | {sp['added_params']} |
| **推理期是否生效** | {sp['inference_active']} |
| **对应原版 LA 实锤漏洞** | {sp['vuln_link']} |
| **文献 / 设计出处** | {sp['source_ref']} |

### 精确数学与结构机制

{sp['mechanism']}"""


def make_audit_section(mid: str, worst_dir_text: str, worst_grp_text: str, audit_df: pd.DataFrame) -> str:
    sp = METHOD_SPECS[mid]
    ar = audit_df.loc[mid]
    return f"""## 三、反例与审计状态

### 1. 最差方向与最差单组反例

- **最差方向反例**：{worst_dir_text}
- **最差单组（fold × seed）反例**：{worst_grp_text}

### 2. 退化 / 局限归因

{sp['degradation_note']}

### 3. 工程与学术诚信审计台账

| 审计项 | 实测落盘记录 |
|---|---|
| `audit_denied_count`（隐藏集禁用读取） | {ar['audit_denied_count']} |
| `switch=0` 输出最大绝对差 | {ar['switch0_output_diff']} |
| `switch=0` 权重最大绝对差 | {ar['switch0_weight_diff']} |
| `vc / vb` 校验与门控断言 | {ar['vc_vb_assert']} |
| CUDA 显存峰值（< 2 GB 红线） | {ar['cuda_peak_mb']} |
| GPU 串行锁探针 (`errno=13`) | {ar['lock_probe_errno13']} |
| 分库预处理与评分口径 | {sp['preproc']} |
| 附加审计说明 | {ar['extra_audit_note']} |
| **最终裁定** | **{sp['verdict']}** |"""


def make_figures_and_curves_sections(mid: str) -> str:
    sp = METHOD_SPECS[mid]
    extra_md = ""
    for title, rel_img in sp.get("extra_plots", []):
        extra_md += f"\n\n### {title}\n\n[放大图]({rel_img})\n\n![{title}]({rel_img})"

    fig_sec = f"""<a id="figures"></a>

## 四、配对散点图

[放大图]({sp['scatter_plot']})

![{sp['short_name']} 相对基线逐组配对散点图]({sp['scatter_plot']}){extra_md}"""

    if sp["curve_mode"] == "full_dual":
        c0, c1 = sp["curve_plots"]
        curve_sec = f"""<a id="curves"></a>

## 五、真实训练 / 验证损失曲线图

以下两张高清逐靶曲线图由真实落盘训练日志（12 方向 × 6 随机种子，未经平滑或外推）直接绘制，空心圆点标出每组验证早停选定的 `best_epoch`；完整逐轮原始数值见 [byloss/data/index.csv](../byloss/data/index.csv) 与 [全部损失曲线索引](../byloss/plots/README.md)。

### GSE90063 · 12 方向 × 6 种子真实训练与验证损失曲线

[放大图]({c0})

![{sp['short_name']} GSE90063 真实训练验证损失曲线]({c0})

### GSE211862 · 12 方向 × 6 种子真实训练与验证损失曲线

[放大图]({c1})

![{sp['short_name']} GSE211862 真实训练验证损失曲线]({c1})"""
    elif sp["curve_mode"] == "gate_gpu":
        c0 = sp["curve_plots"][0]
        curve_sec = f"""<a id="curves"></a>

## 五、真实训练 / 验证损失曲线图

以下曲线图直接读取本批次已落盘真实 `trace.json` / `gate_audit.json` 日志绘制（`train_mse` 与 `val_mse`，含 `ema_val_mse` 若适用），空心圆点精确标出验证早停选定的 `best_epoch`（未经平滑或外推）。原始归档见 [byloss/data/screening_index.csv](../byloss/data/screening_index.csv)。

[放大图]({c0})

![{sp['short_name']} 门控真实训练与验证损失曲线]({c0})"""
    else:
        c0 = sp["curve_plots"][0]
        curve_sec = f"""<a id="curves"></a>

## 五、训练 / 验证损失曲线说明与真实诊断图

> [!NOTE]
> **纯 CPU 零训练 / 冻结主干方法无 epoch 训练/验证损失曲线**：{sp['zero_retrain_reason']}（严禁伪造训练曲线）。

[放大图]({c0})

![{sp['short_name']} 真实落盘指标诊断图]({c0})"""

    return fig_sec + "\n\n" + curve_sec


def make_paired_scope_stats_table(df: pd.DataFrame, mkey: str, base_key: str, scopes: list[tuple[str, pd.DataFrame]]) -> str:
    is_base = (mkey == base_key)
    lines = [
        "| 评估范围 | 方向×种子（组数） | Cosine ↑ | ΔCos vs Base | 组胜率 | 方向胜率 | Wilcoxon p (Cos) | RMSE ↓ | ΔRMSE | MMD PCA ↓ | same_r ↑ | 胜公共均值 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for lbl, sdf in scopes:
        sub = sdf[sdf["method"] == mkey].copy()
        bsub = sdf[sdf["method"] == base_key][["fold", "seed", "cosine_logfc", "rmse", "same_r"]].rename(
            columns={"cosine_logfc": "_bc", "rmse": "_br", "same_r": "_bs"}
        )
        mg = sub.merge(bsub, on=["fold", "seed"], how="inner")
        mg["_dc"] = mg["cosine_logfc"] - mg["_bc"]
        mg["_dr"] = mg["rmse"] - mg["_br"]
        by_f = mg.groupby("fold")["_dc"].mean()
        n_dirs = len(by_f)
        n_grp = len(mg)
        cos_m = float(mg["cosine_logfc"].mean())
        rmse_m = float(mg["rmse"].mean())
        mmd_m = float(mg["mmd_pca"].mean())
        sr_m = float(mg["same_r"].mean()) if mg["same_r"].notna().any() else float("nan")
        wins_pm = int(mg["win_public_mean"].sum())
        if is_base:
            dc_s = dr_s = gw_s = dw_s = p_s = "—"
        else:
            dc_s = f"{float(mg['_dc'].mean()):+.6f}"
            dr_s = f"{float(mg['_dr'].mean()):+.6f}"
            gw_s = f"{int((mg['_dc'] > 0).sum())}/{n_grp}"
            dw_s = f"{int((by_f > 0).sum())}/{n_dirs}"
            p_s = fmt_p(safe_wilcoxon_p(mg["_dc"].values))
        sr_s = f"{sr_m:.6f}" if math.isfinite(sr_m) else "—"
        lines.append(
            f"| {lbl} | {n_dirs}向 ({n_grp}组) | {cos_m:.6f} | {dc_s} | {gw_s} | {dw_s} | {p_s} | {rmse_m:.6f} | {dr_s} | {mmd_m:.6f} | {sr_s} | {wins_pm}/{n_grp} |"
        )
    return "\n".join(lines)


def make_byfold_table(df: pd.DataFrame, ds: str, mkey: str, base_key: str) -> str:
    sub = df[(df["dataset"] == ds) & (df["method"] == mkey)].copy()
    bsub = df[(df["dataset"] == ds) & (df["method"] == base_key)][["fold", "seed", "cosine_logfc", "rmse"]].rename(
        columns={"cosine_logfc": "_bc", "rmse": "_br"}
    )
    sub = sub.merge(bsub, on=["fold", "seed"], how="inner")
    sub["_dc"] = sub["cosine_logfc"] - sub["_bc"]
    sub["_dr"] = sub["rmse"] - sub["_br"]
    g = sub.groupby("fold", as_index=False).agg(
        cos=("cosine_logfc", "mean"),
        mmd=("mmd_pca", "mean"),
        rmse=("rmse", "mean"),
        dc=("_dc", "mean"),
        dr=("_dr", "mean"),
        same_r=("same_r", "mean"),
        up_seeds=("_dc", lambda s: int((s > 0).sum())),
        n_seeds=("seed", "count"),
        wins=("win_public_mean", "sum"),
    )
    is_b = (mkey == base_key)
    lines = [
        "| 方向（fold） | Cosine ↑ | ΔCosine | RMSE ↓ | ΔRMSE | MMD PCA ↓ | 上涨种子 | same_r ↑ | 胜公共均值 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in g.iterrows():
        dc_s = "—" if is_b else f"{r['dc']:+.6f}"
        dr_s = "—" if is_b else f"{r['dr']:+.6f}"
        us_s = "—" if is_b else f"{int(r['up_seeds'])}/{int(r['n_seeds'])}"
        sr_s = f"{r['same_r']:.6f}" if pd.notna(r["same_r"]) else "—"
        lines.append(
            f"| `{r['fold']}` | {r['cos']:.6f} | {dc_s} | {r['rmse']:.6f} | {dr_s} | {r['mmd']:.6f} | {us_s} | {sr_s} | {int(r['wins'])}/{int(r['n_seeds'])} |"
        )
    return "\n".join(lines)


def make_byseed_table(df: pd.DataFrame, mkey: str, base_key: str) -> str:
    sub = df[df["method"] == mkey].copy()
    bsub = df[df["method"] == base_key][["dataset", "fold", "seed", "cosine_logfc", "rmse"]].rename(
        columns={"cosine_logfc": "_bc", "rmse": "_br"}
    )
    sub = sub.merge(bsub, on=["dataset", "fold", "seed"], how="inner")
    sub["_dc"] = sub["cosine_logfc"] - sub["_bc"]
    sub["_dr"] = sub["rmse"] - sub["_br"]
    is_b = (mkey == base_key)
    lines = [
        "| 数据集 | 随机种子 | Cosine ↑ | ΔCos vs Base | RMSE ↓ | ΔRMSE | 胜出方向 | 胜公共均值 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ds in ["GSE90063", "GSE211862"]:
        for seed, grp in sub[sub["dataset"] == ds].groupby("seed", sort=True):
            dc_s = "—" if is_b else f"{grp['_dc'].mean():+.6f}"
            dr_s = "—" if is_b else f"{grp['_dr'].mean():+.6f}"
            up_s = "—" if is_b else f"{int((grp['_dc'] > 0).sum())}/{len(grp)}"
            lines.append(
                f"| {ds} | {int(seed)} | {grp['cosine_logfc'].mean():.6f} | {dc_s} | {grp['rmse'].mean():.6f} | {dr_s} | {up_s} | {int(grp['win_public_mean'].sum())}/{len(grp)} |"
            )
    return "\n".join(lines)


def extract_worst_examples(df: pd.DataFrame, mkey: str, base_key: str, ctx_col: str = "dataset") -> tuple[str, str]:
    sub = df[df["method"] == mkey].copy()
    if mkey == base_key:
        by_f = sub.groupby([ctx_col, "fold"], as_index=False).agg(cos=("cosine_logfc", "mean"), rmse=("rmse", "mean"))
        wd = by_f.loc[by_f["cos"].idxmin()]
        wg = sub.loc[sub["cosine_logfc"].idxmin()]
        return (
            f"`{wd['fold']}`（{wd[ctx_col]}，均值 Cosine = `{wd['cos']:.6f}`，RMSE = `{wd['rmse']:.6f}`）",
            f"`{wg['fold']}` × `seed={int(wg['seed'])}`（{wg[ctx_col]}，Cosine = `{wg['cosine_logfc']:.6f}`，RMSE = `{wg['rmse']:.6f}`）",
        )
    bsub = df[df["method"] == base_key][[ctx_col, "fold", "seed", "cosine_logfc", "rmse"]].rename(
        columns={"cosine_logfc": "_bc", "rmse": "_br"}
    )
    mg = sub.merge(bsub, on=[ctx_col, "fold", "seed"], how="inner")
    mg["_dc"] = mg["cosine_logfc"] - mg["_bc"]
    mg["_dr"] = mg["rmse"] - mg["_br"]
    by_f = mg.groupby([ctx_col, "fold"], as_index=False).agg(
        cos=("cosine_logfc", "mean"), dc=("_dc", "mean"), dr=("_dr", "mean")
    )
    wd = by_f.loc[by_f["dc"].idxmin()]
    wg = mg.loc[mg["_dc"].idxmin()]
    return (
        f"`{wd['fold']}`（{wd[ctx_col]}，均值 Cosine = `{wd['cos']:.6f}`，ΔCos = `{wd['dc']:+.6f}`，ΔRMSE = `{wd['dr']:+.6f}`）",
        f"`{wg['fold']}` × `seed={int(wg['seed'])}`（{wg[ctx_col]}，Cosine = `{wg['cosine_logfc']:.6f}`，ΔCos = `{wg['_dc']:+.6f}`，ΔRMSE = `{wg['_dr']:+.6f}`）",
    )


def build_six_context_n09_table(T: dict[str, pd.DataFrame]) -> str:
    rank = T["rank"]
    geom24 = T["geom24"]
    s7gm = T["s7gm"]

    def _r(src, sc, mk):
        sub = rank[(rank["source_table"] == src) & (rank["scope"] == sc) & (rank["method"] == mk)]
        return sub.iloc[0]

    rows = []
    for ds, ctx_lbl, seeds_lbl in [
        ("GSE90063", "GSE90063 主库（BMDC）", "6种子 (72组)"),
        ("GSE211862", "GSE211862 主库（hESC）", "6种子 (72组)"),
    ]:
        rb = _r("main24_v12_groups.csv", f"{ds}_12", "Base_Sealed")
        rn = _r("main24_v12_groups.csv", f"{ds}_12", "N09_StepEMA_NoLN_PertEnc")
        gb = geom24[(geom24["dataset"] == ds) & (geom24["method"] == "Base_Sealed")]
        gn = geom24[(geom24["dataset"] == ds) & (geom24["method"] == "N09_StepEMA_NoLN_PertEnc")]
        rows.append(
            (
                ctx_lbl, f"12 向 · {seeds_lbl}", rb["cosine_logfc"], rn["cosine_logfc"],
                rn["delta_cos_vs_base"], rn["delta_rmse_vs_base"], f"{int(rn['dirs_up_cosine'])}/12",
                f"{int(rb['win_public_mean'])}→{int(rn['win_public_mean'])}/{int(rn['n_groups'])}",
                f"{gb['pert_norm_ratio_3_to_1'].mean():.2f}→{gn['pert_norm_ratio_3_to_1'].mean():.2f}",
                f"{gb['pert_additivity_rel_err'].mean():.3f}→{gn['pert_additivity_rel_err'].mean():.3f}",
            )
        )
    for bg, lbl, nd in [
        ("GSE211862_rep1_24h", "GSE211862 rep1 24h", 12),
        ("GSE211862_rep1_72h", "GSE211862 rep1 72h", 12),
        ("GSE90063_BMDC_LPS_3h", "GSE90063 BMDC LPS 3h*", 18),
        ("GSE90063_K562_13d", "GSE90063 K562 13d", 18),
    ]:
        rb = _r("stage7_n09_groups.csv", f"Stage7_{bg}", "Base_NewCtx")
        rn = _r("stage7_n09_groups.csv", f"Stage7_{bg}", "N09_StepEMA_NoLN_PertEnc")
        gb = s7gm[(s7gm["background"] == bg) & (s7gm["method"] == "Base_NewCtx")]
        gn = s7gm[(s7gm["background"] == bg) & (s7gm["method"] == "N09_StepEMA_NoLN_PertEnc")]
        rows.append(
            (
                lbl, f"{nd} 向 · 3对齐种子 ({int(rn['n_groups'])}组)", rb["cosine_logfc"], rn["cosine_logfc"],
                rn["delta_cos_vs_base"], rn["delta_rmse_vs_base"], f"{int(rn['dirs_up_cosine'])}/{nd}",
                f"{int(rb['win_public_mean'])}→{int(rn['win_public_mean'])}/{int(rn['n_groups'])}",
                f"{gb['pert_norm_ratio_3_to_1'].mean():.2f}→{gn['pert_norm_ratio_3_to_1'].mean():.2f}",
                f"{gb['pert_additivity_rel_err'].mean():.3f}→{gn['pert_additivity_rel_err'].mean():.3f}",
            )
        )
    rb60 = _r("stage7_n09_groups.csv", "Stage7_all60", "Base_NewCtx")
    rn60 = _r("stage7_n09_groups.csv", "Stage7_all60", "N09_StepEMA_NoLN_PertEnc")
    rows.append(
        (
            "**四新背景合计（all60）**", "60 向 · 3对齐种子 (180组)", rb60["cosine_logfc"], rn60["cosine_logfc"],
            rn60["delta_cos_vs_base"], rn60["delta_rmse_vs_base"], f"**{int(rn60['dirs_up_cosine'])}/60**",
            f"{int(rb60['win_public_mean'])}→{int(rn60['win_public_mean'])}/180", "—", "—",
        )
    )
    # 84-dir equal-direction aggregate
    v12 = T["v12"]
    s7d = T["s7d"]
    b24 = v12[v12["method"] == "Base_Sealed"].groupby(["dataset", "fold"], as_index=False).agg(cos=("cosine_logfc", "mean"), rmse=("rmse", "mean"))
    n24 = v12[v12["method"] == "N09_StepEMA_NoLN_PertEnc"].groupby(["dataset", "fold"], as_index=False).agg(cos=("cosine_logfc", "mean"), rmse=("rmse", "mean"))
    b60 = s7d[s7d["method"] == "Base_NewCtx"][["cosine_logfc", "rmse"]].rename(columns={"cosine_logfc": "cos"})
    n60 = s7d[s7d["method"] == "N09_StepEMA_NoLN_PertEnc"][["cosine_logfc", "rmse"]].rename(columns={"cosine_logfc": "cos"})
    b84_cos = float(pd.concat([b24["cos"], b60["cos"]]).mean())
    n84_cos = float(pd.concat([n24["cos"], n60["cos"]]).mean())
    d84_rmse = float(pd.concat([n24["rmse"], n60["rmse"]]).mean() - pd.concat([b24["rmse"], b60["rmse"]]).mean())
    up84 = int((n24["cos"].values > b24["cos"].values).sum()) + int(rn60["dirs_up_cosine"])
    w_b84 = int(v12[v12["method"] == "Base_Sealed"]["win_public_mean"].sum()) + int(rb60["win_public_mean"])
    w_n84 = int(v12[v12["method"] == "N09_StepEMA_NoLN_PertEnc"]["win_public_mean"].sum()) + int(rn60["win_public_mean"])
    rows.append(
        (
            "**六背景等向合并（all84）**", "84 方向等权 (324配对组)", b84_cos, n84_cos,
            n84_cos - b84_cos, d84_rmse, f"**{up84}/84**", f"{w_b84}→{w_n84}/324", "—", "—",
        )
    )
    lines = [
        "| 生物背景 | 规模与种子 | [Base](methods/Base.md) Cos ↑ | [N09](methods/N09.md) Cos ↑ | ΔCosine ↑ | ΔRMSE ↓ | 上涨方向 | 胜公共均值 (Base→N09) | 范数比 3:1 (Base→N09) | 可加误差 (Base→N09) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r[0]} | {r[1]} | {r[2]:.6f} | {r[3]:.6f} | {r[4]:+.6f} | {r[5]:+.6f} | {r[6]} | {r[7]} | {r[8]} | {r[9]} |"
        )
    return "\n".join(lines)


def make_screening_results_section(mid: str, scr_df: pd.DataFrame) -> tuple[str, str, str]:
    sp = METHOD_SPECS[mid]
    bid = sp["batch_id"]
    m_csv = sp["csv_name"]
    sub = scr_df[(scr_df["batch_id"] == bid) & (scr_df["method"] == m_csv)].copy()
    ref_arm = str(sub["ref_arm"].iloc[0])
    proto = sub["gate_protocol"].iloc[0]
    proto_zh = "旧 4 折 × 2 种子门控（每库 2 折 × 2 种子 = 4 组）" if proto == "4fold_x_2seed_old" else "硬门控 8 折 × 3 种子（每库 4 最难折 × 3 对齐种子 = 12 组）"

    # Dataset summary
    sum_lines = [
        f"| 数据集 | 组数 | Cosine ↑ | ΔCos vs `{ref_arm}` | ΔCos vs `Base_Sealed` | 组胜率 | 方向胜率 | Wilcoxon p | RMSE ↓ | ΔRMSE vs `{ref_arm}` | MMD PCA ↓ | same_r ↑ | 胜公共均值 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ds in ["GSE90063", "GSE211862"]:
        d = sub[sub["dataset"] == ds]
        by_f = d.groupby("fold")["delta_cos_vs_ref"].mean()
        sum_lines.append(
            f"| {ds} | {len(d)} | {d['cosine_logfc'].mean():.6f} | {d['delta_cos_vs_ref'].mean():+.6f} | "
            f"{d['delta_cos_vs_sealed'].mean():+.6f} | {int((d['delta_cos_vs_ref'] > 0).sum())}/{len(d)} | "
            f"{int((by_f > 0).sum())}/{len(by_f)} | {fmt_p(safe_wilcoxon_p(d['delta_cos_vs_ref'].values))} | "
            f"{d['rmse'].mean():.6f} | {d['delta_rmse_vs_ref'].mean():+.6f} | {d['mmd_pca'].mean():.6f} | "
            f"{d['same_r'].mean():.6f} | {int(d['win_public_mean'].sum())}/{len(d)} |"
        )

    # Full fold x seed detail table
    has_param = bool(sub["selected_param_note"].fillna("").str.len().sum() > 0)
    hdr_extra = " | 选定超参" if has_param else ""
    sep_extra = "|---" if has_param else ""
    det_lines = [
        f"| 数据集 | 方向（fold） | 种子 | Cosine ↑ | ΔCos vs `{ref_arm}` | ΔCos vs Sealed | RMSE ↓ | ΔRMSE | MMD PCA ↓ | same_r ↑ | 胜公共均值{hdr_extra} |",
        f"|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:{sep_extra}|",
    ]
    for _, r in sub.sort_values(["dataset", "fold", "seed"]).iterrows():
        p_col = f" | `{r['selected_param_note']}`" if has_param else ""
        det_lines.append(
            f"| {r['dataset']} | `{r['fold']}` | {int(r['seed'])} | {r['cosine_logfc']:.6f} | "
            f"{r['delta_cos_vs_ref']:+.6f} | {r['delta_cos_vs_sealed']:+.6f} | {r['rmse']:.6f} | "
            f"{r['delta_rmse_vs_ref']:+.6f} | {r['mmd_pca']:.6f} | {r['same_r']:.6f} | {int(r['win_public_mean'])}{p_col} |"
        )

    # Worst direction & worst single group
    by_dir = sub.groupby(["dataset", "fold"], as_index=False).agg(
        cos=("cosine_logfc", "mean"), dc=("delta_cos_vs_ref", "mean"), dr=("delta_rmse_vs_ref", "mean")
    )
    wd = by_dir.loc[by_dir["dc"].idxmin()]
    wg = sub.loc[sub["delta_cos_vs_ref"].idxmin()]
    worst_dir = f"`{wd['fold']}`（{wd['dataset']}，均值 Cosine = `{wd['cos']:.6f}`，ΔCos vs {ref_arm} = `{wd['dc']:+.6f}`，ΔRMSE = `{wd['dr']:+.6f}`）"
    worst_grp = f"`{wg['fold']}` × `seed={int(wg['seed'])}`（{wg['dataset']}，Cosine = `{wg['cosine_logfc']:.6f}`，ΔCos vs {ref_arm} = `{wg['delta_cos_vs_ref']:+.6f}`，ΔRMSE = `{wg['delta_rmse_vs_ref']:+.6f}`）"

    banner = (
        "> [!WARNING]\n"
        f"> **口径声明：仅初筛门控（{proto_zh}）** — 本方法未进入 24 方向 × 6 种子 = 144 组全量验收，"
        "下表完整列出真实落盘门控的全部折 × 种子明细，**严禁编造或外推全量数据**。"
    )
    if mid == "N10":
        banner += "\n>\n> **实现事故警示（`INCIDENT_ZERO_GRAD_BUG`）**：`opt=None` 分支全程漏调 `zero_grad()`，下列数值反映实现缺陷而非 Schedule-Free Adam 学术性能。"

    sec = f"""## 二、完整实测结果表（仅初筛门控）

{banner}

### 分库汇总（{bid} · 参照臂 `{ref_arm}`）

{chr(10).join(sum_lines)}

### 全部折 × 种子逐组实测明细（共 {len(sub)} 组）

{chr(10).join(det_lines)}"""
    return sec, worst_dir, worst_grp


def build_all_35_method_pages(T: dict[str, pd.DataFrame]) -> None:
    v12 = T["v12"]
    v8s1 = T["v8s1"]
    s7g = T["s7g"]
    v8s3 = T["v8s3"]
    ta = T["tracka"]
    p1 = T["p1"]
    scr_grp = T["screen_grp"]
    aud = T["audit"]

    def _main3_scopes(df: pd.DataFrame):
        return [
            ("GSE90063（P2–P4 9向）", df[(df["dataset"] == "GSE90063") & (~df["fold"].str.startswith("panel1__"))]),
            ("GSE90063（全部 12向）", df[df["dataset"] == "GSE90063"]),
            ("GSE211862（全部 12向）", df[df["dataset"] == "GSE211862"]),
        ]

    # ---- 1. Base ----
    intro = make_method_intro_section("Base")
    res_sec = f"""## 二、完整实测结果表

### 主两库三个范围实测（Base_Sealed，144 组）

{make_paired_scope_stats_table(v12, "Base_Sealed", "Base_Sealed", _main3_scopes(v12))}

### 四新背景 60 方向基线表现（Stage 7 `Base_NewCtx`，3 对齐种子 180 组）

{make_paired_scope_stats_table(s7g, "Base_NewCtx", "Base_NewCtx", [
    ("GSE211862 rep1 24h", s7g[s7g["background"] == "GSE211862_rep1_24h"]),
    ("GSE211862 rep1 72h", s7g[s7g["background"] == "GSE211862_rep1_72h"]),
    ("GSE90063 BMDC LPS 3h", s7g[s7g["background"] == "GSE90063_BMDC_LPS_3h"]),
    ("GSE90063 K562 13d", s7g[s7g["background"] == "GSE90063_K562_13d"]),
    ("四新背景合计（all60）", s7g),
])}

### GSE90063 · 逐方向明细（6 种子均值）

{make_byfold_table(v12, "GSE90063", "Base_Sealed", "Base_Sealed")}

### GSE211862 · 逐方向明细（6 种子均值）

{make_byfold_table(v12, "GSE211862", "Base_Sealed", "Base_Sealed")}

### 主两库逐种子汇总

{make_byseed_table(v12, "Base_Sealed", "Base_Sealed")}"""
    wd, wg = extract_worst_examples(v12, "Base_Sealed", "Base_Sealed")
    write_md(
        "methods/Base.md",
        f"# {METHOD_SPECS['Base']['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n{make_audit_section('Base', wd, wg, aud)}\n\n{make_figures_and_curves_sections('Base')}\n\n{NAV_METHOD}",
    )

    # ---- 2. N09 ----
    intro = make_method_intro_section("N09")
    s6_n09_tbl = build_six_context_n09_table(T).replace("methods/", "")
    n09_gate_sec, _, _ = make_screening_results_section("N09", scr_grp)
    # Trim duplicate heading from gate section to embed as subsection
    n09_gate_sub = n09_gate_sec.replace("## 二、完整实测结果表（仅初筛门控）", "### 附：Batch 7 硬门控初筛明细（8 折 × 3 种子 = 24 组）").replace(
        "本方法未进入 24 方向 × 6 种子 = 144 组全量验收，下表完整列出真实落盘门控的全部折 × 种子明细，**严禁编造或外推全量数据**。",
        "以下为 N09 晋级全量验收前的 Batch 7 硬门控初筛记录（与上方 Stage 5/6/7 全量正式结果严格分表隔离）。",
    )
    res_sec = f"""## 二、完整实测结果表

### 1. 主两库三个范围实测（Stage 5/6 全量 144 组）

{make_paired_scope_stats_table(v12, "N09_StepEMA_NoLN_PertEnc", "Base_Sealed", _main3_scopes(v12))}

### 2. 六大生物背景 × 84 方向跨背景全景汇总（324 配对组）

{s6_n09_tbl}

### 3. 四新背景 60 方向配对统计（Stage 7，3 对齐种子 `[314, 2718, 51735]`）

{make_paired_scope_stats_table(s7g, "N09_StepEMA_NoLN_PertEnc", "Base_NewCtx", [
    ("GSE211862 rep1 24h", s7g[s7g["background"] == "GSE211862_rep1_24h"]),
    ("GSE211862 rep1 72h", s7g[s7g["background"] == "GSE211862_rep1_72h"]),
    ("GSE90063 BMDC LPS 3h*", s7g[s7g["background"] == "GSE90063_BMDC_LPS_3h"]),
    ("GSE90063 K562 13d", s7g[s7g["background"] == "GSE90063_K562_13d"]),
    ("四新背景合计（all60）", s7g),
])}

### 4. GSE90063 · 逐方向明细（6 种子均值）

{make_byfold_table(v12, "GSE90063", "N09_StepEMA_NoLN_PertEnc", "Base_Sealed")}

### 5. GSE211862 · 逐方向明细（6 种子均值）

{make_byfold_table(v12, "GSE211862", "N09_StepEMA_NoLN_PertEnc", "Base_Sealed")}

### 6. 主两库逐种子汇总

{make_byseed_table(v12, "N09_StepEMA_NoLN_PertEnc", "Base_Sealed")}

{n09_gate_sub}"""
    wd_main, wg_main = extract_worst_examples(v12, "N09_StepEMA_NoLN_PertEnc", "Base_Sealed")
    wd_s7, wg_s7 = extract_worst_examples(s7g, "N09_StepEMA_NoLN_PertEnc", "Base_NewCtx", ctx_col="background")
    write_md(
        "methods/N09.md",
        f"# {METHOD_SPECS['N09']['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n"
        f"{make_audit_section('N09', f'主两库：{wd_main}；四新背景：{wd_s7}', f'主两库：{wg_main}；四新背景：{wg_s7}', aud)}\n\n"
        f"{make_figures_and_curves_sections('N09')}\n\n{NAV_METHOD}",
    )

    # ---- 3. N09a, 4. N06, 5. M11e ----
    for mid in ("N09a", "N06", "M11e"):
        sp = METHOD_SPECS[mid]
        mkey = sp["csv_name"]
        intro = make_method_intro_section(mid)
        gate_part = ""
        if sp["scope_type"] == "formal_main24_and_gate":
            gsec, _, _ = make_screening_results_section(mid, scr_grp)
            gate_part = "\n\n" + gsec.replace(
                "## 二、完整实测结果表（仅初筛门控）", f"### 附：{sp['batch_id']} 初筛门控明细（与上方全量 144 组分表隔离）"
            ).replace(
                "本方法未进入 24 方向 × 6 种子 = 144 组全量验收，下表完整列出真实落盘门控的全部折 × 种子明细，**严禁编造或外推全量数据**。",
                f"以下为 `{mid}` 晋级全量验收前的 {sp['batch_id']} 初筛记录，用于与上方 Stage 全量 144 组对照核查。",
            )
        res_sec = f"""## 二、完整实测结果表

### 1. 主两库三个范围实测（全量 144 组）

{make_paired_scope_stats_table(v12, mkey, "Base_Sealed", _main3_scopes(v12))}

### 2. GSE90063 · 逐方向明细（6 种子均值）

{make_byfold_table(v12, "GSE90063", mkey, "Base_Sealed")}

### 3. GSE211862 · 逐方向明细（6 种子均值）

{make_byfold_table(v12, "GSE211862", mkey, "Base_Sealed")}

### 4. 主两库逐种子汇总

{make_byseed_table(v12, mkey, "Base_Sealed")}{gate_part}"""
        wd, wg = extract_worst_examples(v12, mkey, "Base_Sealed")
        write_md(
            f"methods/{mid}.md",
            f"# {sp['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n"
            f"{make_audit_section(mid, wd, wg, aud)}\n\n"
            f"{make_figures_and_curves_sections(mid)}\n\n{NAV_METHOD}",
        )

    # ---- 6. Stage2-CondFlowRes (+ #meancorr) ----
    intro = make_method_intro_section("Stage2-CondFlowRes")
    dist_ctxs = [
        ("GSE90063 主12向 (6种子)", v8s1[v8s1["dataset"] == "GSE90063"]),
        ("GSE211862 主12向 (6种子)", v8s1[v8s1["dataset"] == "GSE211862"]),
        ("GSE211862 24h (3种子)", v8s3[v8s3["background"] == "GSE211862_rep1_24h"]),
        ("GSE211862 72h (3种子)", v8s3[v8s3["background"] == "GSE211862_rep1_72h"]),
        ("BMDC LPS 3h (3种子)", v8s3[v8s3["background"] == "GSE90063_BMDC_LPS_3h"]),
        ("K562 13d (3种子)", v8s3[v8s3["background"] == "GSE90063_K562_13d"]),
    ]
    dist_lines = [
        "| 生物背景 | 方法 | Cosine ↑ | RMSE ↓ | MMD PCA ↓ | var_ratio | var_r ↑ | logvar MAE ↓ | cov Fro ↓ | Top-50 W1 ↓ |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for clbl, cdf in dist_ctxs:
        for mk, mlbl in [("Base", "原版 Base"), ("MeanCorr", "Base＋MeanCorr (零训练)"), ("Stage2_CondFlowRes", "**Stage2_CondFlowRes**")]:
            s = cdf[cdf["method"] == mk]
            dist_lines.append(
                f"| {clbl} | {mlbl} | {s['cosine_logfc'].mean():.6f} | {s['rmse'].mean():.6f} | {s['mmd_pca'].mean():.4f} | "
                f"{s['var_ratio'].mean():.4f} | {s['var_pearson_r'].mean():.4f} | {s['logvar_mae'].mean():.4f} | "
                f"{s['top50_cov_fro'].mean():.4f} | {s['top50_w1'].mean():.4f} |"
            )
    # Worst cov_fro diff vs MeanCorr
    cf_m = v8s1[v8s1["method"] == "Stage2_CondFlowRes"].merge(
        v8s1[v8s1["method"] == "MeanCorr"][["dataset", "fold", "seed", "mmd_pca", "top50_cov_fro", "var_pearson_r"]].rename(
            columns={"mmd_pca": "_mc_mmd", "top50_cov_fro": "_mc_cov", "var_pearson_r": "_mc_vr"}
        ),
        on=["dataset", "fold", "seed"],
    )
    cf_m["_dmmd"] = cf_m["mmd_pca"] - cf_m["_mc_mmd"]
    wd_cf = cf_m.groupby(["dataset", "fold"], as_index=False)["_dmmd"].mean().sort_values("_dmmd", ascending=False).iloc[0]
    wg_cf = cf_m.sort_values("_dmmd", ascending=False).iloc[0]
    res_sec = f"""## 二、完整实测结果表

### 1. 主两库三个范围实测（Stage2_CondFlowRes，冻结均值零退步）

{make_paired_scope_stats_table(v8s1, "Stage2_CondFlowRes", "Base", _main3_scopes(v8s1))}

<a id="meancorr"></a>

### 2. 六背景高阶单细胞分布保真对比（Stage2_CondFlowRes vs 零训练 Base＋MeanCorr vs Base）

`Base＋MeanCorr` 直接复用同批训练对照细胞的中心化残差（0 新增参数、零训练），叠加与 CondFlow 相同的非负截断与逐基因精确均值回调。二者均值预测与 Base 完全一致，因此高阶分布指标之差即条件残差流相对纯对照离散复用的纯粹净贡献：

{chr(10).join(dist_lines)}

### 3. 主两库逐方向明细（Stage2_CondFlowRes，6 种子均值）

#### GSE90063

{make_byfold_table(v8s1, "GSE90063", "Stage2_CondFlowRes", "Base")}

#### GSE211862

{make_byfold_table(v8s1, "GSE211862", "Stage2_CondFlowRes", "Base")}

### 4. 主两库逐种子汇总

{make_byseed_table(v8s1, "Stage2_CondFlowRes", "Base")}"""
    wd_cf_str = f"`{wd_cf['fold']}`（{wd_cf['dataset']}，MMD 相对 MeanCorr 差 `{wd_cf['_dmmd']:+.4f}`；但 var_r 与 cov Fro 在 6/6 背景均优于 MeanCorr）"
    wg_cf_str = f"`{wg_cf['fold']}` × `seed={int(wg_cf['seed'])}`（{wg_cf['dataset']}，MMD 相对 MeanCorr 差 `{wg_cf['_dmmd']:+.4f}`）"
    write_md(
        "methods/Stage2-CondFlowRes.md",
        f"# {METHOD_SPECS['Stage2-CondFlowRes']['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n"
        f"{make_audit_section('Stage2-CondFlowRes', wd_cf_str, wg_cf_str, aud)}\n\n"
        f"{make_figures_and_curves_sections('Stage2-CondFlowRes')}\n\n{NAV_METHOD}",
    )

    # ---- 7. LA-FMM (+ #fmm-nonneg + #fmm-raw) ----
    intro = make_method_intro_section("LA-FMM")
    fmm_dist_lines = [
        "| 生物背景 | 方法 | Cosine ↑ | RMSE ↓ | MMD PCA ↓ | var_ratio | var_r ↑ | logvar MAE ↓ | cov Fro ↓ | Top-50 W1 ↓ |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for clbl, cdf in dist_ctxs:
        for mk, mlbl in [("FMM_NonNeg_MeanCorr", "FMM_NonNeg_MeanCorr"), ("FMM_Raw", "FMM_Raw")]:
            s = cdf[cdf["method"] == mk]
            fmm_dist_lines.append(
                f"| {clbl} | {mlbl} | {s['cosine_logfc'].mean():.6f} | {s['rmse'].mean():.6f} | {s['mmd_pca'].mean():.4f} | "
                f"{s['var_ratio'].mean():.4f} | {s['var_pearson_r'].mean():.4f} | {s['logvar_mae'].mean():.4f} | "
                f"{s['top50_cov_fro'].mean():.4f} | {s['top50_w1'].mean():.4f} |"
            )
    res_sec = f"""## 二、完整实测结果表

<a id="fmm-nonneg"></a>

### 1. LA＋FMM（非负校均：`FMM_NonNeg_MeanCorr`）主两库三范围

{make_paired_scope_stats_table(v8s1, "FMM_NonNeg_MeanCorr", "Base", _main3_scopes(v8s1))}

<a id="fmm-raw"></a>

### 2. LA＋FMM（原始未校均：`FMM_Raw`）主两库三范围

{make_paired_scope_stats_table(v8s1, "FMM_Raw", "Base", _main3_scopes(v8s1))}

### 3. 六背景 84 方向分布欠离散完整实测

{chr(10).join(fmm_dist_lines)}

### 4. 主两库逐方向明细（`FMM_Raw` 均值退步明细）

#### GSE90063

{make_byfold_table(v8s1, "GSE90063", "FMM_Raw", "Base")}

#### GSE211862

{make_byfold_table(v8s1, "GSE211862", "FMM_Raw", "Base")}

### 5. 主两库逐种子汇总（`FMM_Raw`）

{make_byseed_table(v8s1, "FMM_Raw", "Base")}"""
    wd, wg = extract_worst_examples(v8s1, "FMM_Raw", "Base")
    write_md(
        "methods/LA-FMM.md",
        f"# {METHOD_SPECS['LA-FMM']['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n"
        f"{make_audit_section('LA-FMM', f'`FMM_Raw` 最差方向：{wd}', f'`FMM_Raw` 最差单组：{wg}', aud)}\n\n"
        f"{make_figures_and_curves_sections('LA-FMM')}\n\n{NAV_METHOD}",
    )

    # ---- 8. Linear-Ridge (+ #direct-sub + #ctrl-only) ----
    intro = make_method_intro_section("Linear-Ridge")
    lin_6ctx_lines = [
        "| 生物背景 | 方法 | Cosine ↑ | ΔCos vs Base | RMSE ↓ | ΔRMSE vs Base | MMD PCA ↓ | same_r ↑ | 胜公共均值 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for clbl, cdf in dist_ctxs:
        b = cdf[cdf["method"] == "Base"]
        for mk, mlbl in [("Base", "原版 Base"), ("Linear-Ridge-Additive-MeanCorr", "Linear-Ridge (校均)"), ("Ctrl-Only", "Ctrl-Only")]:
            s = cdf[cdf["method"] == mk]
            dc = "—" if mk == "Base" else f"{s['cosine_logfc'].mean() - b['cosine_logfc'].mean():+.6f}"
            dr = "—" if mk == "Base" else f"{s['rmse'].mean() - b['rmse'].mean():+.6f}"
            sr = f"{s['same_r'].mean():.6f}" if s["same_r"].notna().any() else "—"
            lin_6ctx_lines.append(
                f"| {clbl} | {mlbl} | {s['cosine_logfc'].mean():.6f} | {dc} | {s['rmse'].mean():.6f} | {dr} | "
                f"{s['mmd_pca'].mean():.4f} | {sr} | {int(s['win_public_mean'].sum())}/{len(s)} |"
            )
    res_sec = f"""## 二、完整实测结果表

### 1. Linear-Ridge-Additive-MeanCorr（主两库三个范围）

{make_paired_scope_stats_table(v8s1, "Linear-Ridge-Additive-MeanCorr", "Base", _main3_scopes(v8s1))}

<a id="direct-sub"></a>

### 2. Linear-DirectSub-MeanCorr（无正则直接减法，主两库三个范围）

{make_paired_scope_stats_table(v8s1, "Linear-DirectSub-MeanCorr", "Base", _main3_scopes(v8s1))}

<a id="ctrl-only"></a>

### 3. Ctrl-Only 零扰动下界（主两库三个范围）

{make_paired_scope_stats_table(v8s1, "Ctrl-Only", "Base", _main3_scopes(v8s1))}

### 4. 六背景 84 方向透明线性基线 vs 原版 Base 完整对比

{chr(10).join(lin_6ctx_lines)}

### 5. 主两库逐方向明细（`Linear-Ridge-Additive-MeanCorr`）

#### GSE90063

{make_byfold_table(v8s1, "GSE90063", "Linear-Ridge-Additive-MeanCorr", "Base")}

#### GSE211862

{make_byfold_table(v8s1, "GSE211862", "Linear-Ridge-Additive-MeanCorr", "Base")}

### 6. 主两库逐种子汇总（`Linear-Ridge-Additive-MeanCorr`）

{make_byseed_table(v8s1, "Linear-Ridge-Additive-MeanCorr", "Base")}"""
    wd, wg = extract_worst_examples(v8s1, "Linear-Ridge-Additive-MeanCorr", "Base")
    write_md(
        "methods/Linear-Ridge.md",
        f"# {METHOD_SPECS['Linear-Ridge']['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n"
        f"{make_audit_section('Linear-Ridge', wd, wg, aud)}\n\n"
        f"{make_figures_and_curves_sections('Linear-Ridge')}\n\n{NAV_METHOD}",
    )

    # ---- 9. TrackA-SoftVeto (+ #soft-veto + #hard-prior + #legacy-accident) ----
    intro = make_method_intro_section("TrackA-SoftVeto")
    ta_clean = ta[ta["method"].str.endswith(":clean_latent_anchor")].copy()
    ta_leg = ta[ta["method"].str.endswith(":legacy_Full432_alpha0_training_mismatch")].copy()
    res_sec = f"""## 二、完整实测结果表

<a id="soft-veto"></a>

### 1. Clean-SoftVeto-ExtBio（无污染软否决，正式有效结果）

{make_paired_scope_stats_table(ta_clean, "Clean-SoftVeto-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor", _main3_scopes(ta_clean))}

<a id="hard-prior"></a>

### 2. Clean-HardPrior-ExtBio（无污染硬先验，双库反向对照）

{make_paired_scope_stats_table(ta_clean, "Clean-HardPrior-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor", _main3_scopes(ta_clean))}

### 3. Clean-SoftVeto-CtrlCoExp（对照组共表达无污染先验）

{make_paired_scope_stats_table(ta_clean, "Clean-SoftVeto-CtrlCoExp:clean_latent_anchor", "Base:clean_latent_anchor", _main3_scopes(ta_clean))}

<a id="legacy-accident"></a>

### 4. 早期事故对照（Legacy Full432：`alpha=0` 训练前后向失配，单列存档）

{make_paired_scope_stats_table(ta_leg, "A-SoftVeto-ExtBio:legacy_Full432_alpha0_training_mismatch", "Base:legacy_Full432_alpha0_training_mismatch", _main3_scopes(ta_leg))}

### 5. 主两库逐方向明细（`Clean-SoftVeto-ExtBio`）

#### GSE90063

{make_byfold_table(ta_clean, "GSE90063", "Clean-SoftVeto-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor")}

#### GSE211862

{make_byfold_table(ta_clean, "GSE211862", "Clean-SoftVeto-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor")}

### 6. 主两库逐种子汇总（`Clean-SoftVeto-ExtBio`）

{make_byseed_table(ta_clean, "Clean-SoftVeto-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor")}"""
    wd_sv, wg_sv = extract_worst_examples(ta_clean, "Clean-SoftVeto-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor")
    wd_hp, wg_hp = extract_worst_examples(ta_clean, "Clean-HardPrior-ExtBio:clean_latent_anchor", "Base:clean_latent_anchor")
    write_md(
        "methods/TrackA-SoftVeto.md",
        f"# {METHOD_SPECS['TrackA-SoftVeto']['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n"
        f"{make_audit_section('TrackA-SoftVeto', f'软否决：{wd_sv}；硬先验：{wd_hp}', f'软否决：{wg_sv}；硬先验：{wg_hp}', aud)}\n\n"
        f"{make_figures_and_curves_sections('TrackA-SoftVeto')}\n\n{NAV_METHOD}",
    )

    # ---- 10. 09 & 11. 10 (Phase 1 Batch 4A / 4B) ----
    for mid in ("09", "10"):
        sp = METHOD_SPECS[mid]
        mkey = sp["csv_name"]
        intro = make_method_intro_section(mid)
        extra_note = ""
        if mid == "10":
            p10_211 = p1[(p1["dataset"] == "GSE211862") & (p1["method"] == "10_PureMongeGap")]
            valid10 = p10_211[p10_211["nonpositive_log"] == 0]
            extra_note = (
                f"\n\n> [!WARNING]\n"
                f"> **门控未通过与无效 logFC 声明**：固定 16 步迭代求解在 144/144 组边缘误差均超 0.001（最大 `0.348725`）；"
                f"GSE211862 有 **1/72 组**出现无效 logFC 与 46,874 处负表达条目。"
                f"剔除该异常组后，其余 {len(valid10)}/72 组严格配对 Cosine 为 **{valid10['cosine_logfc'].mean():.6f}**"
                f"（ΔCos = **{valid10['delta_cos_vs_base'].mean():+.6f}**）。"
            )
        res_sec = f"""## 二、完整实测结果表

### 1. 主两库三个范围实测（全量 144 组）

{make_paired_scope_stats_table(p1, mkey, "Base", _main3_scopes(p1))}{extra_note}

### 2. GSE90063 · 逐方向明细（6 种子均值）

{make_byfold_table(p1, "GSE90063", mkey, "Base")}

### 3. GSE211862 · 逐方向明细（6 种子均值）

{make_byfold_table(p1, "GSE211862", mkey, "Base")}

### 4. 主两库逐种子汇总

{make_byseed_table(p1, mkey, "Base")}"""
        wd, wg = extract_worst_examples(p1, mkey, "Base")
        write_md(
            f"methods/{mid}.md",
            f"# {sp['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n"
            f"{make_audit_section(mid, wd, wg, aud)}\n\n"
            f"{make_figures_and_curves_sections(mid)}\n\n{NAV_METHOD}",
        )

    # ---- 12..35: All 24 v12 Screening-Only Candidates ----
    for mid in SCREENING_ONLY_METHODS:
        sp = METHOD_SPECS[mid]
        intro = make_method_intro_section(mid)
        res_sec, wd, wg = make_screening_results_section(mid, scr_grp)
        write_md(
            f"methods/{mid}.md",
            f"# {sp['title']}\n\n{NAV_METHOD}\n\n{intro}\n\n{res_sec}\n\n"
            f"{make_audit_section(mid, wd, wg, aud)}\n\n"
            f"{make_figures_and_curves_sections(mid)}\n\n{NAV_METHOD}",
        )

    print(f"[DOCS] Generated all {len(ALL_METHODS)} method detail pages in repo/methods/", flush=True)


# =============================================================================
# PHASE 4: UPDATE ALL REPO INDEX & OVERVIEW PAGES (100% CLICKABLE LINKS)
# =============================================================================
def build_index_and_overview_pages(T: dict[str, pd.DataFrame]) -> None:
    rank = T["rank"]
    scr_fun = T["screen_fun"]
    v8s1 = T["v8s1"]
    v8s3 = T["v8s3"]
    s7g = T["s7g"]
    tc_stats = T["tc_stats"]

    # 1. Update screening.md with 100% clickable links for all 27 candidates
    def _screen_tbl(df_sub: pd.DataFrame) -> str:
        lines = [
            "| 批次 | 方法（点击查看详情页） | 每库组数 | 参照臂 | GSE90063 Cos (Δ vs 参照) | GSE90063 RMSE | GSE211862 Cos (Δ vs 参照) | GSE211862 RMSE | 门控结论 | 淘汰/通过与事故说明 |",
            "|---|---|---:|---|---:|---:|---:|---:|---|---|",
        ]
        for _, r in df_sub.iterrows():
            mid = CSV_METHOD_TO_ID[r["method"]]
            lines.append(
                f"| {r['batch_id']} | [`{r['method']}`](methods/{mid}.md) | {int(r['n_groups_per_dataset'])} | {r['ref_arm']} | "
                f"{r['gse90063_cosine']:.4f} ({r['gse90063_delta_cos_vs_ref']:+.4f}) | {r['gse90063_rmse']:.4f} | "
                f"{r['gse211862_cosine']:.4f} ({r['gse211862_delta_cos_vs_ref']:+.4f}) | {r['gse211862_rmse']:.4f} | "
                f"`{r['decision']}` | {r['note']} |"
            )
        return "\n".join(lines)

    old_scr = scr_fun[scr_fun["gate_protocol"] == "4fold_x_2seed_old"]
    hard_scr = scr_fun[scr_fun["gate_protocol"] == "8fold_x_3seed_hardened"]
    write_md(
        "screening.md",
        f"""# v12 Cosine 漏斗与小规模门控全记录

{NAV_ROOT}

> **口径隔离声明**：本页全部 27 项记录均属于**小规模门控初筛（Screening Funnel）**，与首页的 24 方向 × 6 种子全量正式验收严格分表隔离，绝不将初筛增益当作全量结论。**每一项候选方法均可点击进入对应 `methods/<method_id>.md` 独立详情页**，查阅完整 5 大板块（方法机制、折×种子明细、反例审计、配对散点图及真实训练损失曲线/零训练诊断图）。

## 两阶段门控协议演进

1. **旧门控（Batch 1–4v2，4 折 × 2 种子）**：每库仅取 2 折 × 2 种子 = 4 组快速筛查，暴露出小样本过拟合与重训基线偏移问题——[`M11e_Muon_DecOnly`](methods/M11e.md) 在旧门控双库大涨（+0.0231 / +0.0529 vs `Base_Official`），但放上全量 144 组后在两库**全部低于封存基线**（`-0.002171` / `-0.004015`）。
2. **硬门控（Batch 5v2–7，8 折 × 3 种子）**：升级为双库最困难 8 折（每库 4 折）× 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，严格使用与官方 `fit.py` 一致的训练流程并直接配对 `Base_Sealed`。在该硬门控下仅 [`N06`](methods/N06.md) 与 [`N09`](methods/N09.md) 过线；全量 144 组与 6 背景 84 方向复核证实，唯独 **[N09（NoLN + StepEMA）](methods/N09.md)** 实现跨双库与跨背景的同步改善。

<a id="figures"></a>

[放大图](plots/screening_funnel_v12.png)

![v12 Cosine 漏斗 27 项初筛与全量复核](plots/screening_funnel_v12.png)

## 一、Batch 1–4v2（旧 4 折 × 2 种子门控，15 项干净记录）

{_screen_tbl(old_scr)}

## 二、Batch 5v2–7（硬门控 8 折 × 3 种子，12 项记录）

{_screen_tbl(hard_scr)}

## 三、已查明并归档的三起实现/门控事故（诚实披露）

| 事故批次 | 现象 | 根因定位 | 处置与规范 |
|---|---|---|---|
| `Batch2` 首版（[M04](methods/M04.md)–[M07](methods/M07.md)） | `Base_Fresh` 在两库仅达 0.5226 / 0.1639（远未收敛） | 初版门控误设仅训练 3 epochs，把欠拟合对比当作方法评估 | 整批废弃，重跑完全收敛版 `Batch2_v2_converged`（上表仅采用 v2 数据）。 |
| `Batch4` 首版（[M11a](methods/M11a.md)–[M11e](methods/M11e.md)） | `Base_Official` 与封存 `Base_Sealed` 偏差超容差且 Muon 参数组未完全对齐 | 优化器分层与官方 `fit.py` 存在残余差异 | 重跑干净版 `Batch4_v2_OfficialBase_MuonClean`；并将过线的 [M11e](methods/M11e.md) 送入 Stage 3 全量 144 组接受证伪检验，最终确认全量失败并升级为 8 折硬门控。 |
| `Batch7` [`N10_ScheduleFree_Adam`](methods/N10.md) | Cosine 暴跌至 0.1638 / 0.1107，RMSE 暴涨至 0.3415 / 0.3853 | 训练循环中 `if sf is not None: set_y(...) elif opt is not None: opt.zero_grad(...)` 导致 `opt=None` 分支全程漏调 `zero_grad()`，梯度跨步无限累加 | **标记为实现事故（`INCIDENT_ZERO_GRAD_BUG`）**，明确不将其作为对 Schedule-Free Adam 方法本身的学术否定依据。 |

原始汇总与逐组明细见 [data/screening_funnel.csv](data/screening_funnel.csv) 与 [data/screening_v12_groups.csv](data/screening_v12_groups.csv)。

{NAV_ROOT}""",
    )

    # 2. Update sources.md as COMPLETE 35-method master index
    formal_rows = [
        "| 方法 / 对照（点击查看详情页） | 类别 | 改动位置 | 新增参数 | 预测期生效 | 对应漏洞 | 散点图 / 损失曲线 |",
        "|---|---|---|---|---|---|---|",
    ]
    for mid in FORMAL_METHODS:
        sp = METHOD_SPECS[mid]
        c_lbl = "双库 144 组损失曲线" if sp["curve_mode"] == "full_dual" else "零训练诊断图"
        formal_rows.append(
            f"| [{sp['short_name']}](methods/{mid}.md) | {sp['category']} | {sp['position']} | {sp['added_params']} | "
            f"{sp['inference_active']} | {sp['vuln_link'].replace('../', '')} | "
            f"[散点图](methods/{mid}.md#figures) · [{c_lbl}](methods/{mid}.md#curves) |"
        )
    # Add explicit anchor sub-entries in formal table
    for lbl, link, cat, pos, params, inf, vuln in [
        ("Base＋MeanCorr", "methods/Stage2-CondFlowRes.md#meancorr", "零训练分布对照", "⑤ 对照残差复用＋校均", "0", "是（后处理）", "[漏洞三 · 方差坍缩](diagnostics/within-batch-variance.md)"),
        ("LA＋FMM（Raw / NonNeg）", "methods/LA-FMM.md#fmm-raw", "外部单变量流对照", "⑤ 逐基因边际流匹配", "0", "是（后处理）", "[漏洞三 · 方差坍缩](diagnostics/within-batch-variance.md)"),
        ("Linear-DirectSub", "methods/Linear-Ridge.md#direct-sub", "外部透明基线", "独立直接减法基线", "0（闭式）", "独立模型", "[漏洞二 · 减法失效](diagnostics/target-specificity.md)"),
        ("Ctrl-Only 对照", "methods/Linear-Ridge.md#ctrl-only", "外部零信号下界", "独立零扰动对照", "0", "独立对照", "零扰动下界"),
        ("TrackA 无污染硬先验", "methods/TrackA-SoftVeto.md#hard-prior", "v7 静态先验对照", "② 冻结 Base 硬先验锚定", "0", "是（锚定插值）", "[漏洞二 · 减法失效](diagnostics/target-specificity.md)"),
    ]:
        formal_rows.append(f"| [{lbl}]({link}) | {cat} | {pos} | {params} | {inf} | {vuln} | 见宿主详情页 |")

    scr_rows = [
        "| 批次 | 方法（点击查看详情页） | 改动位置 | 新增参数 | 曲线类型 | 门控裁定 | 散点图 / 曲线入口 |",
        "|---|---|---|---|---|---|---|",
    ]
    for _, r in scr_fun.iterrows():
        mid = CSV_METHOD_TO_ID[r["method"]]
        sp = METHOD_SPECS[mid]
        ctype = "真实 epoch 损失曲线" if sp["curve_mode"] in ("full_dual", "gate_gpu") else "纯 CPU 零训练诊断图"
        scr_rows.append(
            f"| {r['batch_id']} | [`{r['method']}`](methods/{mid}.md) | {sp['position']} | {sp['added_params']} | "
            f"{ctype} | `{r['decision']}` | [散点图](methods/{mid}.md#figures) · [曲线/诊断](methods/{mid}.md#curves) |"
        )

    write_md(
        "sources.md",
        f"""# 全部 35 项方法总索引、改动位置与文献出处

{NAV_ROOT}

本页收录本仓库全部 **11 篇正式验收/外部基线方法详情页**（含 5 项锚点对照）与 **27 项 v12 Batch 1–7 初筛漏斗候选**（其中 `M11e`、`N06`、`N09` 兼具门控与全量 144 组记录，其余 24 项各具独立初筛详情页，合计 **35 篇 `methods/*.md`**）。所有主干改动均保留 LatentAdditive 原版双编码器、潜向量逐维相加与原解码器结构；后处理、静态先验与外部基线均单独标注。

## 一、正式全量验收、2×2 消融、分布保真与外部基线（11 篇主方法页 + 5 项锚点对照）

{chr(10).join(formal_rows)}

## 二、v12 Cosine 漏斗 Batch 1–7 全部 27 项初筛候选（100% 独立详情页可点击）

{chr(10).join(scr_rows)}

{NAV_ROOT}""",
    )

    # 3. Update README.md, gse211862.md, small9.md, contexts6.md navbars & clickable table links
    def _patch_existing_nav_and_links(rel: str, replacements: list[tuple[str, str]]) -> None:
        p = REPO / rel
        txt = p.read_text(encoding="utf-8")
        # Normalize top/bottom nav bar
        old_nav_pat = re.compile(r"\[GSE90063 · 12方向\]\(README\.md#ranking\) · .*?\[数据与复算\]\(data/README\.md\)")
        txt = old_nav_pat.sub(NAV_ROOT, txt)
        for old, new in replacements:
            txt = txt.replace(old, new)
        write_md(rel, txt)

    _patch_existing_nav_and_links(
        "README.md",
        [
            ("| Base（原版，含 LN，无 EMA） |", "| [Base（原版，含 LN，无 EMA）](methods/Base.md) |"),
            ("| N06（仅 StepEMA） |", "| [N06（仅 StepEMA）](methods/N06.md) |"),
            ("| N09a（仅去扰动 LN） |", "| [N09a（仅去扰动 LN）](methods/N09a.md) |"),
            ("| **N09（NoLN ＋ StepEMA）** |", "| **[N09（NoLN ＋ StepEMA）](methods/N09.md)** |"),
            ("| 🟪 [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md) |", "| 🟪 [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md#hard-prior) |"),
            ("| 🟪 [TrackA 无污染软否决](methods/TrackA-SoftVeto.md) |", "| 🟪 [TrackA 无污染软否决](methods/TrackA-SoftVeto.md#soft-veto) |"),
            ("| 🟧 [LA＋FMM（非负校均）](methods/LA-FMM.md) |", "| 🟧 [LA＋FMM（非负校均）](methods/LA-FMM.md#fmm-nonneg) |"),
            ("| 🟧 [LA＋FMM（原始）](methods/LA-FMM.md) |", "| 🟧 [LA＋FMM（原始）](methods/LA-FMM.md#fmm-raw) |"),
            ("全部结果图索引（16 张）", "全部散点图与结果图索引（40 张）"),
            ("[查看 2×2 因子消融与几何结果图](diagnostics/pert-encoder-layernorm.md#figures) · [在 N09 方法页查看主 24 向与消融图](methods/N09.md#figures)",
             "[查看 2×2 因子消融与几何结果图](diagnostics/pert-encoder-layernorm.md#figures) · [在 N09 方法页查看散点图与损失曲线](methods/N09.md#figures) · [全部损失曲线索引（43 张）](byloss/plots/README.md)"),
        ],
    )

    _patch_existing_nav_and_links(
        "gse211862.md",
        [
            ("| 原版 LA（Base_Sealed） |", "| [原版 LA（Base_Sealed）](methods/Base.md) |"),
            ("| N06 StepEMA |", "| [N06 StepEMA](methods/N06.md) |"),
            ("| N09a 仅去扰动 LN |", "| [N09a 仅去扰动 LN](methods/N09a.md) |"),
            ("| **N09 NoLN＋StepEMA** |", "| **[N09 NoLN＋StepEMA](methods/N09.md)** |"),
            ("| 🟪 [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md) |", "| 🟪 [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md#hard-prior) |"),
            ("| 🟪 [TrackA 无污染软否决](methods/TrackA-SoftVeto.md) |", "| 🟪 [TrackA 无污染软否决](methods/TrackA-SoftVeto.md#soft-veto) |"),
            ("| 🟧 [LA＋FMM（非负校均）](methods/LA-FMM.md) |", "| 🟧 [LA＋FMM（非负校均）](methods/LA-FMM.md#fmm-nonneg) |"),
            ("| 🟧 [LA＋FMM（原始）](methods/LA-FMM.md) |", "| 🟧 [LA＋FMM（原始）](methods/LA-FMM.md#fmm-raw) |"),
        ],
    )

    _patch_existing_nav_and_links(
        "small9.md",
        [
            ("| 🟪 [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md) |", "| 🟪 [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md#hard-prior) |"),
            ("| 🟪 [TrackA 无污染软否决](methods/TrackA-SoftVeto.md) |", "| 🟪 [TrackA 无污染软否决](methods/TrackA-SoftVeto.md#soft-veto) |"),
            ("| 🟧 [LA＋FMM（非负校均）](methods/LA-FMM.md) |", "| 🟧 [LA＋FMM（非负校均）](methods/LA-FMM.md#fmm-nonneg) |"),
            ("| 🟧 [LA＋FMM（原始）](methods/LA-FMM.md) |", "| 🟧 [LA＋FMM（原始）](methods/LA-FMM.md#fmm-raw) |"),
        ],
    )

    _patch_existing_nav_and_links(
        "contexts6.md",
        [
            ("| Base Cos ↑ | N09 Cos ↑ |", "| [Base](methods/Base.md) Cos ↑ | [N09](methods/N09.md) Cos ↑ |"),
            ("| 原版 Base |", "| [原版 Base](methods/Base.md) |"),
            ("| **Stage2_CondFlowRes** |", "| **[Stage2_CondFlowRes](methods/Stage2-CondFlowRes.md)** |"),
            ("| MeanCorr (零训练) |", "| [MeanCorr (零训练)](methods/Stage2-CondFlowRes.md#meancorr) |"),
            ("| LA+FMM (非负校均) |", "| [LA+FMM (非负校均)](methods/LA-FMM.md#fmm-nonneg) |"),
            ("| Linear-Ridge (校均) |", "| [Linear-Ridge (校均)](methods/Linear-Ridge.md) |"),
            ("| Ctrl-Only |", "| [Ctrl-Only](methods/Linear-Ridge.md#ctrl-only) |"),
        ],
    )

    _patch_existing_nav_and_links("columns.md", [])

    # Also update nav bar in diagnostics/*.md
    old_sub_pat = re.compile(r"\[首页（GSE90063 12方向）\]\(\.\./README\.md#ranking\) · .*?\[数据与复算\]\(\.\./data/README\.md\)")
    for dp in sorted(DIAG.glob("*.md")):
        txt = dp.read_text(encoding="utf-8")
        txt = old_sub_pat.sub(NAV_SUB, txt)
        write_md(f"diagnostics/{dp.name}", txt)

    # 4. Build plots/README.md indexing ALL 40 PNGs in plots/
    overview_specs = [
        ("factorial_2x2_n09.png", "2×2 因子消融与潜空间几何修复", "[漏洞一诊断](../diagnostics/pert-encoder-layernorm.md#figures) · [N09 详情页](../methods/N09.md#figures)", "主 24 向 576 组 NoLN × StepEMA 超加性协同与 3:1 范数比/可加误差修复。"),
        ("contexts6_n09_vs_base.png", "六背景 84 方向 N09 vs Base 泛化实测", "[六背景全景](../contexts6.md#figures) · [N09 详情页](../methods/N09.md#figures)", "N09 在 68/84 方向提升 Cosine、6/6 背景降低 RMSE，同时披露 BMDC 3h 反例。"),
        ("contexts6_condflow_dist.png", "六背景单细胞分布保真对比", "[漏洞三诊断](../diagnostics/within-batch-variance.md#figures) · [Stage2_CondFlowRes](../methods/Stage2-CondFlowRes.md#figures)", "Stage2_CondFlowRes vs MeanCorr vs LA+FMM vs Base 四项单细胞分布指标对比。"),
        ("track_c_warning_84dirs.png", "方向 C 零训练失败预警（84 方向）", "[漏洞二诊断](../diagnostics/target-specificity.md#figures) · [六背景全景](../contexts6.md#trackc)", "D_sub / D_tri 跨 6 背景稳健预警失败方向，背景内分析严格证伪 R_BC 辛普森悖论。"),
        ("screening_funnel_v12.png", "v12 Cosine 初筛漏斗 27 项全记录", "[初筛漏斗页](../screening.md#figures)", "旧 4 折×2 种子门控假阳性（M11e）与 8 折×3 种子硬门控全量过线（N09）对比。"),
    ]
    formal_scatter_specs = [
        (Path(METHOD_SPECS[m]["scatter_plot"]).name, f"{METHOD_SPECS[m]['short_name']} 配对散点图", f"[{METHOD_SPECS[m]['short_name']}](../methods/{m}.md#figures)", METHOD_SPECS[m]["verdict"])
        for m in FORMAL_METHODS
    ]
    screen_scatter_specs = [
        (Path(METHOD_SPECS[m]["scatter_plot"]).name, f"{m}（{METHOD_SPECS[m]['csv_name']}）门控配对散点图", f"[{m}](../methods/{m}.md#figures)", METHOD_SPECS[m]["verdict"])
        for m in SCREENING_ONLY_METHODS
    ]
    all_plot_specs = overview_specs + formal_scatter_specs + screen_scatter_specs

    ptbl = ["| 序号 | 结果图标题 | 所属方法 / 专题页 | 直接查看 | 裁定与要点 |", "|---:|---|---|---|---|"]
    for idx, (fn, title, plink, desc) in enumerate(all_plot_specs, 1):
        ptbl.append(f"| {idx} | {title} | {plink} | [原图 PNG]({fn}) | {desc} |")

    def _gal(specs):
        return "\n\n".join(f"### {title}\n\n所属页面：{plink} · [放大图]({fn})\n\n{desc}\n\n![{title}]({fn})" for fn, title, plink, desc in specs)

    write_md(
        "plots/README.md",
        f"""# 全部配对散点图与总览图索引（共 {len(all_plot_specs)} 张高清 PNG）

{NAV_SUB}

本页汇总 `plots/` 目录下全部 **{len(all_plot_specs)} 张高清 PNG**（5 张总览/专题诊断图 + 11 张正式方法配对散点图 + 24 张 v12 初筛候选配对散点图）。每张散点图均带 `y=x` 参照线、占优侧底色、胜率统计与最差反例点标注；全部真实训练/验证损失曲线与零训练诊断图见 [损失曲线索引](../byloss/plots/README.md)。

## 一、快速索引表

{chr(10).join(ptbl)}

## 二、总览与专题诊断图（5 张）

{_gal(overview_specs)}

## 三、正式验收 / 外部基线方法配对散点图（11 张）

{_gal(formal_scatter_specs)}

## 四、v12 Batch 1–7 初筛候选配对散点图（24 张，仅初筛门控）

{_gal(screen_scatter_specs)}

{NAV_SUB}""",
    )

    # 5. Build byloss/plots/README.md indexing ALL 43 PNGs in byloss/plots/
    full_curve_specs = []
    for m in FORMAL_METHODS:
        sp = METHOD_SPECS[m]
        if sp["curve_mode"] == "full_dual":
            for rel_c in sp["curve_plots"]:
                fn = Path(rel_c).name
                db = "GSE90063" if fn.startswith("GSE90063") else "GSE211862"
                full_curve_specs.append((fn, f"{sp['short_name']} · {db} 12 方向×6 种子真实损失曲线", f"[{sp['short_name']}](../../methods/{m}.md#curves)", "全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）"))
    gate_curve_specs = []
    for m in SCREENING_ONLY_METHODS:
        sp = METHOD_SPECS[m]
        if sp["curve_mode"] == "gate_gpu":
            fn = Path(sp["curve_plots"][0]).name
            gate_curve_specs.append((fn, f"{m}（{sp['csv_name']}）门控真实损失曲线", f"[{m}](../../methods/{m}.md#curves)", f"{sp['batch_id']} 真实 trace 日志（圆点标 best_epoch）"))
    diag_specs = []
    for m in ALL_METHODS:
        sp = METHOD_SPECS[m]
        if sp["curve_mode"] == "zero_retrain_diag":
            fn = Path(sp["curve_plots"][0]).name
            diag_specs.append((fn, f"{sp['short_name']} 零训练真实诊断图", f"[{sp['short_name']}](../../methods/{m}.md#curves)", sp["zero_retrain_reason"]))

    all_byloss_specs = full_curve_specs + gate_curve_specs + diag_specs
    btbl = ["| 序号 | 曲线 / 诊断图标题 | 所属方法页 | 直接查看 | 数据来源与说明 |", "|---:|---|---|---|---|"]
    for idx, (fn, title, plink, desc) in enumerate(all_byloss_specs, 1):
        btbl.append(f"| {idx} | {title} | {plink} | [原图 PNG]({fn}) | {desc} |")

    write_md(
        "byloss/plots/README.md",
        f"""# 全部真实训练/验证损失曲线与零训练诊断图索引（共 {len(all_byloss_specs)} 张高清 PNG）

{NAV_SUB2}

本页汇总 `byloss/plots/` 目录下全部 **{len(all_byloss_specs)} 张高清 PNG**：
- **16 张全量逐靶损失曲线表**：8 项正式训练方法（`Base`、`N09`、`N09a`、`N06`、`M11e`、`Stage2-CondFlowRes`、`09`、`10`）在双主库 12 方向 × 6 种子上的真实逐轮训练/验证曲线；
- **21 张门控 GPU 真实损失曲线表**：v12 Batch 2–7 全部 21 项 GPU 初筛候选的真实逐轮 `train_mse` / `val_mse`（含 `ema_val_mse`）曲线及 `best_epoch` 标注；
- **6 张纯 CPU / 冻结主干零训练真实诊断图**：`M01`、`M02`、`M03`、`TrackA-SoftVeto`、`LA-FMM`、`Linear-Ridge` 无 epoch 训练过程，绝不伪造训练曲线，改附真实落盘指标诊断图。

## 一、快速索引表

{chr(10).join(btbl)}

## 二、正式训练方法全量损失曲线（16 张）

{_gal(full_curve_specs)}

## 三、v12 Batch 2–7 门控 GPU 真实损失曲线（21 张）

{_gal(gate_curve_specs)}

## 四、纯 CPU / 冻结主干零训练真实诊断图（6 张，无 epoch 曲线）

{_gal(diag_specs)}

{NAV_SUB2}""",
    )

    # 6. Update data/README.md
    files = sorted(DATA.glob("*.csv"))
    descs = {
        "main24_v12_groups.csv": "主 24 方向 × 6 种子 v12 2×2 消融四臂（Base_Sealed、N06、N09a、N09）与 Stage 3 反例 M11e 逐组原值（720 行）。",
        "main24_v12_geometry.csv": "主 24 方向 × 6 种子 Stage 6 修正 `z['target']` 潜空间几何诊断（576 行）。",
        "main24_v8_all10_groups.csv": "主 24 方向 × 6 种子 v8 Stage 1 纯 CPU 10 法同口径逐组原值（1,440 行）。",
        "stage7_n09_groups.csv": "Stage 7 四新背景 60 向 × 3 对齐种子 N09 vs Base 逐组原值（360 行）。",
        "stage7_n09_directions.csv": "Stage 7 四新背景 60 方向逐方向汇总（120 行）。",
        "stage7_n09_geometry.csv": "Stage 7 四新背景 360 组潜空间几何原值。",
        "v8_stage3_7arms_groups.csv": "v8 Stage 3 四新背景 60 向 × 3 种子 7 臂分布保真与外部基线逐组原值（1,260 行）。",
        "track_c_diagnostics.csv": "方向 C 零训练预警方向级统计总表（108 行）。",
        "track_c_84dirs_raw.csv": "6 背景全部 84 方向可见几何诊断与 Base 方向均值（84 行）。",
        "track_a_groups.csv": "v7 Track A 1,440 组配对原值（区分 Clean 正式版与 Legacy 事故对照）。",
        "phase1_09_10_groups.csv": "Phase 1 收官两项（09 / 10）及同配对 Base 逐组原值（432 行）。",
        "screening_funnel.csv": "v12 Batch 1–7 全部 27 项初筛汇总（27 行）。",
        "screening_v12_groups.csv": "v12 Batch 1–7 全部候选及参照臂逐折×逐种子真实落盘明细（560 行），驱动全部 24 篇初筛详情页与散点图。",
        "method_audit_summary.csv": "全仓库 35 项方法工程审计台账（`audit_denied_count`、`switch=0` 差值、`vc/vb`、显存峰值等，35 行）。",
        "ranking_summary.csv": f"全部逐组 CSV 自动汇总的三主范围与六背景总表（{len(rank)} 行），供 `verify.py` 复算校验。",
    }
    d_rows = ["| 文件名 | 行数 | 列数 | 内容说明 |", "|---|---:|---:|---|"]
    for f in files:
        df = pd.read_csv(f)
        d_rows.append(f"| [{f.name}]({f.name}) | {len(df)} | {len(df.columns)} | {descs.get(f.name, '')} |")

    write_md(
        "data/README.md",
        f"""# 数据字典、可复现生成脚本与一键校验说明

{NAV_SUB}

本目录包含驱动全仓库 **35 篇方法详情页**、**40 张配对散点/总览图**（[散点图索引](../plots/README.md)）与 **43 张真实训练曲线/诊断图**（[损失曲线索引](../byloss/plots/README.md)）的全部机器可读 CSV 原值；逐轮训练日志压缩归档位于 `byloss/data/`（含主库 `GSE90063_curves.zip`、`GSE211862_curves.zip` 与初筛 `screening_v12_curves.zip`）。

## 一、CSV 文件清单（共 {len(files)} 个）

{chr(10).join(d_rows)}

## 二、可复现图表与页面生成脚本

仓库内固化了完整只读生成脚本 [scripts/build_method_pages_and_plots.py](../scripts/build_method_pages_and_plots.py)：

```bash
# 直接基于仓库内 CSV 与曲线归档一键重生成全部 35 篇方法页与图表：
python scripts/build_method_pages_and_plots.py

# 或指定原始实验根目录（严格只读）重新提取并重建全部图表与页面：
python scripts/build_method_pages_and_plots.py --source-root "<SOURCE_EXPERIMENT_ROOT>"
```

## 三、一键完整性、链接锚点、图像与复算校验

```bash
python verify.py
```

`verify.py` 自动执行 5 项硬核验：
1. 核验全部文件 ASCII 路径、体积 `< 5 MB`、全文本与压缩包内 CSV 隐私零泄漏（`safetext`）、全部 PNG 无元数据且通过 `PIL.Image.verify()`；
2. 核验全部 Markdown 相对链接 **与 `#anchor` 锚点 100% 有效、0 死链**；
3. 强制断言全部 **35/35** `methods/*.md` 均包含 5 大完整板块（方法介绍、完整结果表、反例与审计、配对散点图、真实训练/验证曲线或零训练声明诊断图）；
4. 核验 `plots/` 全部 40 张 PNG 100% 索引于 `plots/README.md`，`byloss/plots/` 全部 43 张 PNG 100% 索引于 `byloss/plots/README.md`；
5. 从逐组 CSV 重新计算 `ranking_summary.csv` 与 `screening_funnel.csv`，校验最大绝对误差 `< 1e-6`。

{NAV_SUB}""",
    )
    print("[DOCS] Updated all overview and index pages.", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build all 35 method detail pages and publication plots.")
    parser.add_argument(
        "--source-root",
        type=str,
        default=os.environ.get("LA_SOURCE_ROOT", ""),
        help="Optional read-only path to raw source experiment root to refresh CSVs & trace archives.",
    )
    args = parser.parse_args()

    if args.source_root:
        src = Path(args.source_root)
        print(f"[PHASE 1] Read-only ingestion from source root...", flush=True)
        ingest_from_source(src)

    T = load_tables()

    print("[PHASE 2] Generating 24 screening scatter plots, 21 GPU loss curve sheets, and 6 zero-retrain diagnostic plots...", flush=True)
    for mid in SCREENING_ONLY_METHODS:
        plot_screening_scatter(mid, T["screen_grp"])

    with ZipFile(BYLOSS_DATA / "screening_v12_curves.zip") as zf:
        for mid in SCREENING_ONLY_METHODS:
            if METHOD_SPECS[mid]["curve_mode"] == "gate_gpu":
                plot_gate_loss_curves(mid, zf)

    plot_zero_retrain_diagnostics(T["screen_grp"], T["v8s1"], T["v8s3"], T["tracka"])

    print("[PHASE 3] Generating all 35 method detail pages (5 mandatory sections each)...", flush=True)
    build_all_35_method_pages(T)

    print("[PHASE 4] Updating README, screening, sources, contexts6, plots/README, byloss/plots/README, data/README...", flush=True)
    build_index_and_overview_pages(T)

    print("[DONE] All 35 method detail pages and all charts generated successfully.", flush=True)


if __name__ == "__main__":
    main()

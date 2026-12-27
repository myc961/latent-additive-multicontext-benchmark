# -*- coding: utf-8 -*-
"""One-click integrity, recomputation, link, image, and privacy verification for this repository."""
from pathlib import Path
import re
import sys
import numpy as np
import pandas as pd
from PIL import Image

REPO = Path(__file__).resolve().parent
DATA = REPO / "data"
PLOTS = REPO / "plots"

# Build privacy regex without embedding literal forbidden tokens in source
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
ASCII_PATH_RE = re.compile(r"^[a-zA-Z0-9._/-]+$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
MAX_FILE_BYTES = 5 * 1024 * 1024


def check_files_and_privacy():
    files = [p for p in sorted(REPO.rglob("*")) if p.is_file() and ".git" not in p.parts]
    assert files, "Repository is empty"
    for p in files:
        rel = p.relative_to(REPO).as_posix()
        assert ASCII_PATH_RE.fullmatch(rel), f"Non-ASCII or invalid path: {rel}"
        sz = p.stat().st_size
        assert sz < MAX_FILE_BYTES, f"File too large ({sz} B): {rel}"
        if p.suffix == ".png":
            with Image.open(p) as im:
                assert not im.info, f"PNG metadata present in {rel}: {im.info}"
                im.verify()
        else:
            assert p.suffix in (".md", ".csv", ".py"), f"Unexpected extension: {rel}"
            txt = p.read_text(encoding="utf-8")
            m = SAFE_RE.search(txt)
            assert not m, f"Privacy violation in {rel}: {m.group(0)!r}"
    print(f"[PASS] Files, ASCII paths, size (<5MB), PNG verify, privacy scan: {len(files)} files")
    return files


def check_markdown_links():
    md_files = sorted(REPO.rglob("*.md"))
    link_count = 0
    for md in md_files:
        txt = md.read_text(encoding="utf-8")
        for target in LINK_RE.findall(txt):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md.parent / path_part).resolve()
            assert resolved.exists(), f"Broken link in {md.relative_to(REPO)}: {target}"
            link_count += 1
    print(f"[PASS] Markdown relative links & images: {link_count} links across {len(md_files)} pages")


def recompute_scope_row(df: pd.DataFrame, base_method: str, method: str):
    base_df = df[df["method"] == base_method][["fold", "seed", "cosine_logfc", "rmse"]].rename(
        columns={"cosine_logfc": "_bc", "rmse": "_br"}
    )
    g = df[df["method"] == method].merge(base_df, on=["fold", "seed"], how="left")
    g["_dc"] = g["cosine_logfc"] - g["_bc"]
    g["_dr"] = g["rmse"] - g["_br"]
    by_fold = g.groupby("fold")["_dc"].mean()
    return {
        "n_dirs": int(len(by_fold)),
        "n_groups": int(len(g)),
        "cosine_logfc": float(g["cosine_logfc"].mean()),
        "mmd_pca": float(g["mmd_pca"].mean()),
        "rmse": float(g["rmse"].mean()),
        "delta_cos_vs_base": float(g["_dc"].mean()) if method != base_method else 0.0,
        "delta_rmse_vs_base": float(g["_dr"].mean()) if method != base_method else 0.0,
        "win_public_mean": int(g["win_public_mean"].sum()),
    }


def check_recomputation():
    expected_csvs = [
        "main24_v12_groups.csv",
        "main24_v12_geometry.csv",
        "main24_v8_all10_groups.csv",
        "stage7_n09_groups.csv",
        "stage7_n09_directions.csv",
        "stage7_n09_geometry.csv",
        "v8_stage3_7arms_groups.csv",
        "track_c_diagnostics.csv",
        "track_c_84dirs_raw.csv",
        "track_a_groups.csv",
        "phase1_09_10_groups.csv",
        "screening_funnel.csv",
        "ranking_summary.csv",
    ]
    tables = {}
    for name in expected_csvs:
        p = DATA / name
        assert p.exists(), f"Missing CSV: {name}"
        tables[name] = pd.read_csv(p)
        assert len(tables[name]) > 0, f"Empty CSV: {name}"

    rank = tables["ranking_summary.csv"]
    max_err = 0.0
    checked = 0

    for _, r in rank.iterrows():
        src = r["source_table"]
        scope = r["scope"]
        m = r["method"]
        df = tables[src]

        if scope == "GSE90063_12":
            sdf = df[df["dataset"] == "GSE90063"]
        elif scope == "GSE90063_P2P4_9":
            sdf = df[(df["dataset"] == "GSE90063") & (~df["fold"].str.startswith("panel1__"))]
        elif scope == "GSE211862_12":
            sdf = df[df["dataset"] == "GSE211862"]
        elif scope == "Stage7_all60":
            sdf = df
        elif scope.startswith("Stage7_"):
            bg = scope[len("Stage7_"):]
            sdf = df[df["background"] == bg]
        elif scope == "v8Stage3_all60":
            sdf = df
        elif scope.startswith("v8Stage3_"):
            bg = scope[len("v8Stage3_"):]
            sdf = df[df["background"] == bg]
        else:
            raise AssertionError(f"Unknown scope: {scope}")

        if src == "main24_v12_groups.csv":
            base_m = "Base_Sealed"
        elif src == "stage7_n09_groups.csv":
            base_m = "Base_NewCtx"
        elif src == "track_a_groups.csv":
            if m.endswith(":clean_latent_anchor"):
                sdf = sdf[sdf["method"].str.endswith(":clean_latent_anchor")]
                base_m = "Base:clean_latent_anchor"
            else:
                sdf = sdf[sdf["method"].str.endswith(":legacy_Full432_alpha0_training_mismatch")]
                base_m = "Base:legacy_Full432_alpha0_training_mismatch"
        else:
            base_m = "Base"

        rec = recompute_scope_row(sdf, base_m, m)
        assert rec["n_dirs"] == int(r["n_dirs"]), (scope, m, rec["n_dirs"], r["n_dirs"])
        assert rec["n_groups"] == int(r["n_groups"]), (scope, m, rec["n_groups"], r["n_groups"])
        assert rec["win_public_mean"] == int(r["win_public_mean"]), (scope, m)
        for col in ["cosine_logfc", "mmd_pca", "rmse", "delta_cos_vs_base", "delta_rmse_vs_base"]:
            err = abs(rec[col] - float(r[col]))
            max_err = max(max_err, err)
            assert err < 1e-6, f"Recomputation mismatch {scope}/{m}/{col}: {err}"
        checked += 1

    print(f"[PASS] Recomputed all {checked} rows in ranking_summary.csv (max abs diff = {max_err:.3e} < 1e-6)")

    # Cross-check key numbers appear verbatim in Markdown pages
    md_checks = [
        ("README.md", "main24_v12_groups.csv", "GSE90063_12", "N09_StepEMA_NoLN_PertEnc"),
        ("README.md", "main24_v12_groups.csv", "GSE90063_12", "Base_Sealed"),
        ("gse211862.md", "main24_v12_groups.csv", "GSE211862_12", "N09_StepEMA_NoLN_PertEnc"),
        ("small9.md", "main24_v12_groups.csv", "GSE90063_P2P4_9", "N09_StepEMA_NoLN_PertEnc"),
        ("contexts6.md", "stage7_n09_groups.csv", "Stage7_all60", "N09_StepEMA_NoLN_PertEnc"),
    ]
    for md_name, src, scope, m in md_checks:
        txt = (REPO / md_name).read_text(encoding="utf-8")
        row = rank[(rank["source_table"] == src) & (rank["scope"] == scope) & (rank["method"] == m)].iloc[0]
        val_str = f"{row['cosine_logfc']:.6f}"
        assert val_str in txt, f"Value {val_str} for {scope}/{m} not found in {md_name}"
    print(f"[PASS] Cross-checked {len(md_checks)} key Markdown leaderboard values against ranking_summary.csv")


def main():
    check_files_and_privacy()
    check_markdown_links()
    check_recomputation()
    print("ALL VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()

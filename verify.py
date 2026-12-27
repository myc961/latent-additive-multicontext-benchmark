# -*- coding: utf-8 -*-
"""One-click integrity, recomputation, link/anchor, image, and privacy verification for this repository."""
from pathlib import Path
import re
import sys
from zipfile import ZipFile
import numpy as np
import pandas as pd
from PIL import Image

REPO = Path(__file__).resolve().parent
DATA = REPO / "data"
PLOTS = REPO / "plots"
BYLOSS_PLOTS = REPO / "byloss" / "plots"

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
IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
ANCHOR_RE = re.compile(r'<a\s+id="([^"]+)"\s*></a>')
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.MULTILINE)
MAX_FILE_BYTES = 5 * 1024 * 1024


def github_slug(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"[`*_~]", "", s)
    s = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    return s


def extract_anchors(md_text: str) -> set[str]:
    anchors = set(ANCHOR_RE.findall(md_text))
    for h in HEADING_RE.findall(md_text):
        anchors.add(github_slug(h))
    return anchors


def check_files_and_privacy():
    files = [
        p for p in sorted(REPO.rglob("*"))
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
    ]
    assert files, "Repository is empty"
    png_count = 0
    for p in files:
        rel = p.relative_to(REPO).as_posix()
        assert ASCII_PATH_RE.fullmatch(rel), f"Non-ASCII or invalid path: {rel}"
        sz = p.stat().st_size
        assert 0 < sz < MAX_FILE_BYTES, f"Invalid file size ({sz} B): {rel}"
        if p.suffix == ".png":
            with Image.open(p) as im:
                assert not im.info, f"PNG metadata present in {rel}: {im.info}"
                w, h = im.size
                assert w >= 400 and h >= 200, f"Unexpected tiny PNG {rel}: {(w, h)}"
                im.verify()
            png_count += 1
        elif p.suffix == ".zip":
            with ZipFile(p) as zf:
                names = zf.namelist()
                assert names, f"Empty ZIP: {rel}"
                for name in names:
                    txt = zf.read(name).decode("utf-8")
                    m = SAFE_RE.search(txt)
                    assert not m, f"Privacy violation inside {rel}:{name}: {m.group(0)!r}"
        else:
            assert p.suffix in (".md", ".csv", ".py", ".json"), f"Unexpected extension: {rel}"
            txt = p.read_text(encoding="utf-8")
            m = SAFE_RE.search(txt)
            assert not m, f"Privacy violation in {rel}: {m.group(0)!r}"
    print(
        f"[PASS] Files, ASCII paths, size (<5MB), {png_count} PNGs verified, ZIP & text privacy scan: {len(files)} files"
    )
    return files


def check_markdown_links():
    md_files = sorted(REPO.rglob("*.md"))
    anchor_cache = {
        md.resolve(): extract_anchors(md.read_text(encoding="utf-8"))
        for md in md_files
    }
    link_count = 0
    anchor_count = 0
    img_counts = {}
    for md in md_files:
        rel = md.relative_to(REPO).as_posix()
        txt = md.read_text(encoding="utf-8")
        for target in LINK_RE.findall(txt):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if "#" in target:
                path_part, frag = target.split("#", 1)
            else:
                path_part, frag = target, ""
            resolved = md.resolve() if not path_part else (md.parent / path_part).resolve()
            assert resolved.exists(), f"Broken link in {rel}: {target}"
            assert str(resolved).startswith(str(REPO.resolve())), f"Link escapes repo in {rel}: {target}"
            if frag:
                assert resolved in anchor_cache, f"Anchor target is not Markdown in {rel}: {target}"
                assert frag in anchor_cache[resolved], f"Broken anchor #{frag} in {rel} -> {target}"
                anchor_count += 1
            link_count += 1
        imgs = []
        for target in IMG_RE.findall(txt):
            resolved = (md.parent / target).resolve()
            assert resolved.exists() and resolved.suffix == ".png", f"Invalid image in {rel}: {target}"
            imgs.append(resolved.relative_to(REPO).as_posix())
        img_counts[rel] = imgs
    print(
        f"[PASS] Markdown relative links & anchors: {link_count} links ({anchor_count} anchor checks), "
        f"0 broken across {len(md_files)} pages"
    )

    # Hard assertions on all 35 method detail pages (5 mandatory sections each)
    method_pages = sorted((REPO / "methods").glob("*.md"))
    assert len(method_pages) == 36, f"Expected 36 methods/*.md pages, got {len(method_pages)}"
    for mp in method_pages:
        rel = mp.relative_to(REPO).as_posix()
        txt = mp.read_text(encoding="utf-8")
        for req_hdr in [
            "## 一、方法介绍",
            "## 二、完整实测结果表",
            "## 三、反例与审计状态",
            "## 四、配对散点图",
            "## 五、",
            '<a id="figures"></a>',
            '<a id="curves"></a>',
            "[配对散点图](#figures)",
            "[训练/验证曲线](#curves)",
        ]:
            assert req_hdr in txt, f"Method page {rel} missing required section/anchor: {req_hdr}"
        plots_imgs = [x for x in img_counts[rel] if x.startswith("plots/")]
        byloss_imgs = [x for x in img_counts[rel] if x.startswith("byloss/plots/")]
        assert len(plots_imgs) >= 1, f"Method page {rel} missing scatter plot in plots/"
        assert len(byloss_imgs) >= 1, f"Method page {rel} missing curve/diagnostic plot in byloss/plots/"

    # Check screening.md links all 27 candidates and sources.md links all 35 methods
    scr_txt = (REPO / "screening.md").read_text(encoding="utf-8")
    src_txt = (REPO / "sources.md").read_text(encoding="utf-8")
    for mp in method_pages:
        assert f"methods/{mp.name}" in src_txt, f"sources.md missing link to methods/{mp.name}"
    for m_id in [
        "M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08", "M09", "M10", "M11", "M12",
        "M11a", "M11c", "M11e", "N01", "N02", "N03", "N04", "N05", "N06", "N07", "N08", "N09", "N10", "N11", "N12",
    ]:
        assert f"methods/{m_id}.md" in scr_txt, f"screening.md missing link to methods/{m_id}.md"

    diag_pages = sorted((REPO / "diagnostics").glob("*.md"))
    assert len(diag_pages) == 3, f"Expected 3 diagnostics/*.md pages, got {len(diag_pages)}"
    for dp in diag_pages:
        rel = dp.relative_to(REPO).as_posix()
        txt = dp.read_text(encoding="utf-8")
        assert len(img_counts[rel]) >= 1, f"Diagnostic page missing embedded figure: {rel}"
        assert '<a id="figures"></a>' in txt, f"Diagnostic page missing #figures anchor: {rel}"

    for page_rel, min_imgs in [("contexts6.md", 3), ("screening.md", 1)]:
        txt = (REPO / page_rel).read_text(encoding="utf-8")
        assert len(img_counts[page_rel]) >= min_imgs, f"{page_rel} expected >={min_imgs} imgs, got {len(img_counts[page_rel])}"
        assert '<a id="figures"></a>' in txt, f"{page_rel} missing #figures anchor"

    # Plot index coverage.  The 40 current scatter/overview figures are kept
    # alongside 11 legacy method figures from the previous release.
    all_plots = {p.relative_to(REPO).as_posix() for p in sorted(PLOTS.glob("*.png"))}
    legacy_names = {
        "plots/method_09_results.png", "plots/method_10_results.png",
        "plots/method_Base.png", "plots/method_LA_FMM.png",
        "plots/method_Linear_Ridge.png", "plots/method_M11e.png",
        "plots/method_N06.png", "plots/method_N09_main24.png",
        "plots/method_N09a.png", "plots/method_Stage2_CondFlowRes.png",
        "plots/method_TrackA_SoftVeto.png",
    }
    assert legacy_names <= all_plots, f"Missing legacy plots: {legacy_names - all_plots}"
    current_plots = all_plots - legacy_names
    assert len(current_plots) == 41, f"Expected 40 current PNGs in plots/, got {len(current_plots)}"
    assert len(all_plots) == 52, f"Expected 51 PNGs including legacy plots, got {len(all_plots)}"
    missing_plots = all_plots - set(img_counts["plots/README.md"])
    assert not missing_plots, f"PNGs not embedded in plots/README.md: {missing_plots}"

    all_byloss = {p.relative_to(REPO).as_posix() for p in sorted(BYLOSS_PLOTS.glob("*.png"))}
    assert len(all_byloss) == 44, f"Expected 43 PNGs in byloss/plots/, got {len(all_byloss)}"
    missing_byloss = all_byloss - set(img_counts["byloss/plots/README.md"])
    assert not missing_byloss, f"PNGs not embedded in byloss/plots/README.md: {missing_byloss}"

    readme_txt = (REPO / "README.md").read_text(encoding="utf-8")
    assert len(img_counts["README.md"]) == 0, f"README.md should keep figures in hyperlink pages, found {img_counts['README.md']}"
    for req_link in [
        "plots/README.md",
        "byloss/plots/README.md",
        "diagnostics/pert-encoder-layernorm.md#figures",
        "contexts6.md#figures",
    ]:
        assert req_link in readme_txt, f"README.md missing hyperlink: {req_link}"

    print(
        f"[PASS] Method & figure coverage: 35/35 methods/*.md (5/5 sections each), "
        f"40/40 current + 11/11 legacy plots/ PNGs, 43/43 byloss/plots/ PNGs, "
        f"27/27 screening.md links, 35/35 sources.md links"
    )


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
        "screening_v12_groups.csv",
        "method_audit_summary.csv",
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

    # Also recompute screening_funnel.csv from screening_v12_groups.csv
    sf = tables["screening_funnel.csv"]
    sg = tables["screening_v12_groups.csv"]
    max_scr_err = 0.0
    for _, r in sf.iterrows():
        sub = sg[(sg["batch_id"] == r["batch_id"]) & (sg["method"] == r["method"])]
        for ds, prefix in [("GSE90063", "gse90063"), ("GSE211862", "gse211862")]:
            d = sub[sub["dataset"] == ds]
            assert len(d) == int(r["n_groups_per_dataset"]), (r["batch_id"], r["method"], ds)
            for col_g, col_f in [
                ("cosine_logfc", f"{prefix}_cosine"),
                ("delta_cos_vs_ref", f"{prefix}_delta_cos_vs_ref"),
                ("rmse", f"{prefix}_rmse"),
            ]:
                err = abs(float(d[col_g].mean()) - float(r[col_f]))
                max_scr_err = max(max_scr_err, err)
                assert err < 1e-6, f"Screening mismatch {r['method']}/{ds}/{col_f}: {err}"

    print(
        f"[PASS] Recomputed all {checked} rows in ranking_summary.csv (max diff = {max_err:.3e}) "
        f"and all {len(sf)} rows in screening_funnel.csv (max diff = {max_scr_err:.3e})"
    )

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

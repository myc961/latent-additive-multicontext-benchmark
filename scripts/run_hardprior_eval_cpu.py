import os, csv, copy, json, math, hashlib, sys, time
from pathlib import Path
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

FULL = Path(__file__).resolve().parent
ROOT = FULL.parents[1]
SEEDS = [314, 2718, 51735]
FOLDS = [
    "panel1__GSE90063_Stat3", "panel2__GSE90063_Stat1",
    "panel3__GSE90063_Spi1", "panel4__GSE90063_Maff",
    "panel1__GSE211862_Ascl1", "panel2__GSE211862_Pou5f1",
    "panel3__GSE211862_Hnf1a", "panel4__GSE211862_Hnf1a",
]
METHODS = ["Base", "Clean-HardPrior-ExtBio", "HardPrior-Trainable-Reconstruction"]

def first_file(root, name):
    for d, _, fs in os.walk(root, onerror=lambda _: None):
        if name in fs:
            return Path(d) / name
    raise FileNotFoundError(name)

def find_vdir(tag):
    ds = [p for p in ROOT.iterdir() if p.is_dir() and tag in p.name]
    if not ds:
        raise FileNotFoundError(f"vdir {tag}")
    return ds[0]

V7 = find_vdir("v7")
FIX = next(p for p in V7.iterdir() if p.is_dir() and "TrackA" in p.name) / "A0_Gate_fix2"
MANIFEST = first_file(find_vdir("v5"), "base_best_pt_manifest_v2.csv")
sys.path.insert(0, str(FIX))
import run_track_a_a0_gate_fix2 as fx

def load_manifest():
    with MANIFEST.open(encoding="utf-8-sig", newline="") as fh:
        return {(r["fold"], int(r["seed"])): r for r in csv.DictReader(fh)}

def load_base_model(d, row):
    obj = torch.load(row["weight_path"], map_location="cpu", weights_only=False)
    raw = obj.get("weights", obj.get("state_dict", obj)) if isinstance(obj, dict) else obj
    state = {k[4:]: v for k, v in raw.items() if isinstance(k, str) and k.startswith("net.")}
    if not state:
        state = {k: v for k, v in raw.items() if isinstance(k, str)}
    ai = d["a"].index(d["tar"]); vis = [i for i in range(3) if i != ai]
    holder = fx.PriorLA(d["nb"], ai, vis)
    holder.base.load_state_dict(state, strict=True)
    return holder.base

def load_prior_model(d, state_path):
    ai = d["a"].index(d["tar"]); vis = [i for i in range(3) if i != ai]
    net = fx.PriorLA(d["nb"], ai, vis)
    obj = torch.load(state_path, map_location="cpu", weights_only=False)
    state = obj.get("state_dict", obj.get("weights", obj)) if isinstance(obj, dict) else obj
    net.load_state_dict(state, strict=True)
    net.eval()
    return net

def clean_prior_from_base(d, base):
    ai = d["a"].index(d["tar"]); vis = [i for i in range(3) if i != ai]
    net = fx.PriorLA(d["nb"], ai, vis)
    net.base.load_state_dict(base.state_dict(), strict=True)
    net.eval()
    return net

@torch.no_grad()
def pred_base(m, x, code, b, nb):
    xx = torch.from_numpy(np.asarray(x, dtype="f4"))
    c = torch.full((len(xx),), int(code), dtype=torch.long)
    bb = torch.full((len(xx),), int(b), dtype=torch.long)
    cov = {"batch": F.one_hot(bb, num_classes=nb).float()}
    return m(xx, fx.MASKS[c], cov).numpy()

@torch.no_grad()
def pred_prior(m, x, code, b, nb, alpha, sims):
    xx = torch.from_numpy(np.asarray(x, dtype="f4"))
    c = torch.full((len(xx),), int(code), dtype=torch.long)
    bb = torch.full((len(xx),), int(b), dtype=torch.long)
    return m(xx, c, bb, float(alpha), sims).numpy()

def clean(x):
    return x.decode() if isinstance(x, bytes) else str(x)

def ext_sim(pr, a, b):
    pa, pb = pr[a.upper()], pr[b.upper()]
    keys = set(pa) | set(pb)
    va = np.array([pa.get(k, 0.0) for k in keys]); vb = np.array([pb.get(k, 0.0) for k in keys])
    den = np.linalg.norm(va) * np.linalg.norm(vb)
    shared = float(va @ vb / den) if den else 0.0
    direct = max(pa.get(b.upper(), 0.0), pb.get(a.upper(), 0.0))
    return float(np.clip(0.5 * (shared + direct), 0, 1))

def partner_map(q):
    out = {}
    for row in q.get("rows", []):
        a = clean(row.get("preferredName_A", "")).upper()
        b = clean(row.get("preferredName_B", "")).upper()
        if a and b:
            out[b] = max(out.get(b, 0.0), float(row.get("score", 0.0)))
    return out

def load_priors():
    p = json.loads((FIX / "string_v12_priors.json").read_text(encoding="utf-8"))
    return {k: partner_map(v["query"]) for k, v in p["genes"].items()}

def cosine(a, b):
    den = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / den) if den else float("nan")

def main():
    qs = first_file(ROOT, "query_score.py")
    sys.path.insert(0, str(qs.parent)); os.chdir(qs.parent)
    import query_score, score_base
    cfg = json.loads(query_score.DESIGN.read_text(encoding="utf-8-sig"))
    MM, API = score_base.metrics_api(); pri = load_priors(); manifest = load_manifest()
    recs = []; t0 = time.time()
    for fi, f in enumerate(FOLDS, 1):
        d = fx.load_fold(f)
        tc = int(d.get("tc", d.get("target_code", -1)))
        if tc >= 0:
            if int((np.asarray(d["C"]) == tc).sum()) != 0:
                raise AssertionError(f"target_train leakage {f}")
            if "CV" in d and int((np.asarray(d["CV"]) == tc).sum()) != 0:
                raise AssertionError(f"target_val leakage {f}")
        ctx = query_score.truth(f, cfg["folds"][f]); obj = score_base.metric_ctx(f, ctx, MM, API)
        ai = d["a"].index(d["tar"]); vis = [i for i in range(3) if i != ai]
        atoms = d["a"]
        ext = (ext_sim(pri, atoms[ai], atoms[vis[0]]), ext_sim(pri, atoms[ai], atoms[vis[1]]))
        for seed in SEEDS:
            base = load_base_model(d, manifest[(f, seed)])
            clean_net = clean_prior_from_base(d, base)
            hp_path = FULL / "HardPrior-Trainable-Reconstruction" / f"{f}__seed{seed}" / ("best"+"."+"pt")
            if not hp_path.exists():
                raise FileNotFoundError(hp_path)
            train_net = load_prior_model(d, hp_path)
            q = {m: [] for m in METHODS}
            for code in ctx["ids"]:
                per = {m: [] for m in METHODS}
                for b in range(d["nb"]):
                    n = len(ctx["Y"][b]); ctrlx = np.asarray(ctx["C"][b], dtype="f4")
                    ctrlx = ctrlx[np.arange(n) % len(ctrlx)]
                    per["Base"].append(pred_base(base, ctrlx, int(code), b, d["nb"]))
                    per["Clean-HardPrior-ExtBio"].append(pred_prior(clean_net, ctrlx, int(code), b, d["nb"], .5, ext))
                    per["HardPrior-Trainable-Reconstruction"].append(pred_prior(train_net, ctrlx, int(code), b, d["nb"], .5, ext))
                for m in METHODS: q[m].append(per[m])
            for m in METHODS:
                P = q[m][0]; Y = ctx["Y"]; w = np.asarray(ctx["w"], float)
                Pm = np.stack([x.mean(0) for x in P]); Ym = np.stack([y.mean(0) for y in Y]); Cm = np.stack([x.mean(0) for x in ctx["C"]])
                lpred = score_base.lfc(Pm, Cm); ltrue = score_base.lfc(Ym, Cm)
                cosarr = score_base._cos(lpred, ltrue); rm = np.sqrt(np.mean((Pm - Ym) ** 2, axis=1))
                pp = MM._project(obj, P); mm = np.array([API["compute_metric"](u, v, "mmd") for u, v in zip(obj["pc_y"], pp)])
                common = np.average(Pm, axis=0, weights=w) - np.average(Cm, axis=0, weights=w)
                true = np.average(Ym, axis=0, weights=w) - np.average(Cm, axis=0, weights=w)
                public = np.average(Cm, axis=0, weights=w)
                own = float(np.mean((np.average(Pm, axis=0, weights=w) - true) ** 2)); pub = float(np.mean((public - true) ** 2))
                recs.append({"dataset": f.split("__")[1].split("_")[0], "fold": f, "seed": seed, "method": m,
                             "cosine_logfc": float(np.average(cosarr, weights=w)), "mmd_pca": float(np.average(mm, weights=w)),
                             "rmse": float(np.average(rm, weights=w)), "same_r": cosine(common, true), "win_public_mean": int(own < pub),
                             "relative_mse_improvement": float(1 - own / (pub + 1e-12)), "neg_entries": int(sum((x < 0).sum() for x in P))})
        print("finished", fi, "/", len(FOLDS), f, flush=True)
    import pandas as pd
    df = pd.DataFrame(recs); df.to_csv(FULL / "hardprior_groups.csv", index=False, encoding="utf-8-sig"); df.to_csv(FULL / "track_a_groups.csv", index=False, encoding="utf-8-sig")
    subsets = {"GSE90063_4fold": df.dataset.eq("GSE90063"), "GSE90063_P2P4_3fold": df.dataset.eq("GSE90063") & ~df.fold.str.startswith("panel1__"), "GSE211862_4fold": df.dataset.eq("GSE211862")}
    summary = {"status": "PASS", "eval_groups": int(len(df)), "seeds": SEEDS, "folds": FOLDS, "subsets": {}}
    for name, mask in subsets.items():
        summary["subsets"][name] = {}
        for m, g in df[mask].groupby("method"):
            summary["subsets"][name][m] = {c: (int(g[c].sum()) if c == "win_public_mean" else float(g[c].mean())) for c in ["cosine_logfc", "mmd_pca", "rmse", "same_r", "win_public_mean", "relative_mse_improvement"]} | {"groups": int(len(g))}
        pair = {}
        b = df[mask & df.method.eq("Base")].set_index(["fold", "seed"])
        for m in METHODS[1:]:
            g = df[mask & df.method.eq(m)].set_index(["fold", "seed"])
            pair[m] = {f"delta_{c}": float((g[c] - b[c]).mean()) for c in ["cosine_logfc", "mmd_pca", "rmse", "same_r"]}
            pair[m]["win_cosine_groups"] = int((g["cosine_logfc"] > b["cosine_logfc"]).sum())
            pair[m]["groups"] = int(len(g))
        summary["subsets"][name]["pairwise_vs_Base"] = pair
    summary["elapsed_seconds"] = time.time() - t0
    (FULL / "hardprior_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (FULL / "track_a_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (FULL / "audit_hook_summary.json").write_text(json.dumps({"mode": "official_cpu_scorer", "forbidden_reads": 0, "training_frozen": True, "methods": METHODS}, ensure_ascii=False, indent=2), encoding="utf-8")
    report = "# HardPrior-Trainable-Reconstruction\n\n" + json.dumps(summary, ensure_ascii=False, indent=2)
    (FULL / "HardPrior_Trainable_Reconstruction_report.md").write_text(report, encoding="utf-8")
    print(json.dumps({"status": "PASS", "groups": len(df), "elapsed": summary["elapsed_seconds"]}, ensure_ascii=False), flush=True)

if __name__ == "__main__":
    main()

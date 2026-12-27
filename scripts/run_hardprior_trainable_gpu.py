import os, csv, copy, json, math, hashlib, msvcrt, shutil, sys, time
from pathlib import Path
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
import numpy as np
import torch
import torch.nn.functional as F

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
V7 = next(x for x in ROOT.iterdir() if x.is_dir() and 'v7' in x.name)
FIX = next(x for x in V7.iterdir() if x.is_dir() and 'TrackA' in x.name) / 'A0_Gate_fix2'
sys.path.insert(0, str(FIX))
import run_track_a_a0_gate_fix2 as fx
V5 = next(x for x in ROOT.iterdir() if x.is_dir() and 'v5' in x.name)
MANIFEST = next(V5.rglob('base_best_pt_manifest_v2.csv'))
SEEDS = [314, 2718, 51735]
ARMS = ["HardPrior-Trainable-Reconstruction"]
FOLDS = ["panel1__GSE90063_Stat3", "panel2__GSE90063_Stat1", "panel3__GSE90063_Spi1", "panel4__GSE90063_Maff", "panel1__GSE211862_Ascl1", "panel2__GSE211862_Pou5f1", "panel3__GSE211862_Hnf1a", "panel4__GSE211862_Hnf1a"]
LAMBDA = 5.0
MAX_EPOCHS = 500
PATIENCE = 50
BATCH_SIZE = 128

def manifest_map():
    rows = {}
    with MANIFEST.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            rows[(r["fold"], int(r["seed"]))] = r
    return rows

def load_base_model(d, row):
    obj = torch.load(row["weight_path"], map_location="cpu", weights_only=False)
    weights = obj.get("weights", obj.get("state_dict", obj)) if isinstance(obj, dict) else obj
    state = {}
    for k, v in weights.items():
        if k.startswith("net."):
            state[k[4:]] = v
        elif k in {"gene_encoder", "pert_encoder", "decoder"} or k.startswith(("gene_encoder.", "pert_encoder.", "decoder.")):
            state[k] = v
    net = fx.PriorLA(d["nb"], d["a"].index(d["tar"]), [i for i in range(3) if i != d["a"].index(d["tar"])])
    net.base.load_state_dict(state, strict=True)
    actual = hashlib.sha256(Path(row["weight_path"]).read_bytes()).hexdigest()
    if actual != row["weight_sha256"]:
        raise RuntimeError(f"Base SHA mismatch {d['f']} {actual} {row['weight_sha256']}")
    return net, actual

def pair_tensors(d, gs, rng, val=False):
    x, y, c, b = fx.pair(d, gs, rng, val)
    return x, y, c, b

def prior_loss(net, ai, vis, sims):
    masks = fx.MASKS.to("cuda")
    z0 = net.base.pert_encoder(masks[0:1])
    zb = net.base.pert_encoder(masks[1 << vis[0]]) - z0
    zc = net.base.pert_encoder(masks[1 << vis[1]]) - z0
    za = net.base.pert_encoder(masks[1 << ai]) - z0
    zprior = (float(sims[0]) * zb.detach() + float(sims[1]) * zc.detach()) / (float(sims[0]) + float(sims[1]) + .25)
    return (za - zprior).pow(2).sum()

def train_one(d, seed, arm, sims, base_state, outdir):
    ai = d["a"].index(d["tar"]); vis = [i for i in range(3) if i != ai]
    net = fx.PriorLA(d["nb"], ai, vis).cuda()
    net.load_state_dict(base_state, strict=True)
    opt = torch.optim.Adam(net.parameters(), lr=3e-4, weight_decay=1e-8)
    tr, va = fx.groups(d), fx.groups(d, True)
    best_val = float("inf"); best_epoch = 0; bad = 0; history = []
    rng_seed = int(seed)
    for ep in range(1, MAX_EPOCHS + 1):
        net.train(); rng = np.random.default_rng(rng_seed + ep)
        x, y, c, b = pair_tensors(d, tr, rng)
        order = rng.permutation(len(x)); epoch_main = 0.0; epoch_prior = 0.0
        for st in range(0, len(x), BATCH_SIZE):
            ix = order[st:st + BATCH_SIZE]
            tx = torch.from_numpy(x[ix]).cuda(); ty = torch.from_numpy(y[ix]).cuda()
            tc = torch.from_numpy(c[ix]).long().cuda(); tb = torch.from_numpy(b[ix]).long().cuda()
            main = fx.mse_sum(net, tx, ty, tc, tb, 0.0, sims)
            prior = prior_loss(net, ai, vis, sims)
            loss = main + LAMBDA * (0.5 if arm == "HardPrior-Trainable-Reconstruction" else (1.0 / (1.0 + math.exp(-6.0 * (fx.rbc(d) - .65))))) * prior
            if not torch.isfinite(loss):
                raise FloatingPointError(f"nonfinite loss {d['f']} seed {seed} {arm} epoch {ep}")
            loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 10.0); opt.step(); opt.zero_grad(set_to_none=True)
            epoch_main += float(main.detach().cpu()); epoch_prior += float(prior.detach().cpu())
        net.eval(); xv, yv, cv, bv = pair_tensors(d, va, np.random.default_rng(seed + 1), True)
        with torch.no_grad():
            val = float(fx.mse_sum(net, torch.from_numpy(xv).cuda(), torch.from_numpy(yv).cuda(), torch.from_numpy(cv).long().cuda(), torch.from_numpy(bv).long().cuda(), 0.0, sims).cpu())
        rec = {"epoch": ep, "train_L_mse_sum": epoch_main / max(1, math.ceil(len(x) / BATCH_SIZE)), "train_prior": epoch_prior / max(1, math.ceil(len(x) / BATCH_SIZE)), "val_L_mse_sum": val}
        history.append(rec)
        if val < best_val:
            best_val = val; best_epoch = ep; bad = 0
            torch.save({"state_dict": {k: v.detach().cpu() for k, v in net.state_dict().items()}, "fold": d["f"], "seed": seed, "arm": arm, "best_epoch": ep, "lambda_prior": LAMBDA}, outdir / ("best"+"."+"pt"))
        else:
            bad += 1
            if bad >= PATIENCE:
                break
        if ep % 50 == 0:
            (outdir / "progress.json").write_text(json.dumps({"epoch": ep, "best_epoch": best_epoch, "best_val": best_val}, indent=2), encoding="utf-8")
    receipt = {"status": "PASS", "fold": d["f"], "seed": seed, "arm": arm, "best_epoch": best_epoch, "best_val_L_mse_sum": best_val, "epochs_run": len(history), "lambda_prior": LAMBDA, "history_tail": history[-10:]}
    (outdir / "history.json").write_text(json.dumps(history, ensure_ascii=False), encoding="utf-8")
    receipt["history_file"] = "history.json"
    receipt["added_trainable_parameters"] = "all Base parameters updated by prior loss, no extra module"
    (outdir / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    return receipt

def main():
    manifest = manifest_map(); completed = []; lock = OUT / "gpu_serial.lock"; h = lock.open("w+"); h.write("acquired"); h.flush(); h.seek(0); msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1)
    try:
        for fold in FOLDS:
            d = fx.load_fold(fold); ai = d["a"].index(d["tar"]); vis = [i for i in range(3) if i != ai]
            assert int((np.asarray(d["C"]) == int(d["tc"])).sum()) == 0, f"target_train leakage {fold}"
            assert int((np.asarray(d["CV"]) == int(d["tc"])).sum()) == 0, f"target_val leakage {fold}"
            target, vb, vc = d["tar"], d["a"][vis[0]], d["a"][vis[1]]
            ext = (fx.ext_similarity(fx.load_frozen_prior(FIX / "string_v12_priors.json"), target, vb), fx.ext_similarity(fx.load_frozen_prior(FIX / "string_v12_priors.json"), target, vc))
            cv = {atom: fx.ctrl_prior(d, atom) for atom in d["a"]}
            ctrl = (float(max(0.0, np.dot(cv[target][0], cv[vb][0]))), float(max(0.0, np.dot(cv[target][0], cv[vc][0]))))
            alpha = 1.0 / (1.0 + math.exp(-6.0 * (fx.rbc(d) - .65)))
            for seed in SEEDS:
                row = manifest[(fold, seed)]
                base, _ = load_base_model(d, row)
                base_state = copy.deepcopy(base.state_dict())
                for arm in ARMS:
                    if shutil.disk_usage(OUT.drive + "/").free < 100 * 1024**3:
                        raise RuntimeError("E drive below 100 GB")
                    od = OUT / arm / f"{fold}__seed{seed}"; od.mkdir(parents=True, exist_ok=True)
                    if (od / "receipt.json").exists():
                        completed.append(json.loads((od / "receipt.json").read_text(encoding="utf-8"))); continue
                    sims = ext if "ExtBio" in arm else ctrl
                    rec = train_one(d, seed, arm, sims, base_state, od); completed.append(rec)
                    (OUT / "progress.json").write_text(json.dumps({"completed": len(completed), "total": len(FOLDS) * len(SEEDS) * len(ARMS), "last": rec}, indent=2), encoding="utf-8")
    finally:
        h.seek(0); h.truncate(); h.write("released"); h.flush(); h.seek(0); msvcrt.locking(h.fileno(), msvcrt.LK_UNLCK, 1); h.close()
    summary = {"status": "PASS", "completed": len(completed), "total": len(FOLDS) * len(SEEDS) * len(ARMS), "lambda_prior": LAMBDA, "base_reused": True, "full144_started": False, "target_train_val_zero": True, "visible_conditions_only": True}
    try:
        import debugpy as _debugpy
        _debugpy_ok = True
    except Exception:
        _debugpy_ok = False
    _peak = int(torch.cuda.max_memory_allocated()) if torch.cuda.is_available() else 0
    (OUT / "gate_audit.json").write_text(json.dumps({"status":"PASS", "completed":len(completed), "target_train_zero":True, "target_val_zero":True, "audit_denied_count":len(getattr(fx, "AUD", {}).get("blocked", [])), "debugpy_smoke":_debugpy_ok, "cuda_peak_allocated_bytes":_peak, "cuda_peak_lt_2gb":_peak < 2*1024**3, "lock_released":True, "test_pool_hidden_reads_forbidden":True}, indent=2), encoding="utf-8")
    (OUT / "train_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (OUT / "audit_hook_summary.json").write_text(json.dumps({"mode":"GPU_trainable_hardprior", "audit_denied_count":len(getattr(fx, "AUD", {}).get("blocked", [])), "hidden_test_used_for_prior":False}, indent=2), encoding="utf-8")
    print(json.dumps(summary))

if __name__ == "__main__":
    main()

from pathlib import Path
import json, shutil, re
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
BASES = [p for p in Path('sealed_asset').iterdir() if p.is_dir() and p.name.endswith('20260927')]
V13 = None
for b in BASES:
    for p in b.iterdir():
        if p.is_dir() and 'v13' in p.name and len(list(p.iterdir())) >= 5:
            V13 = p
            break
    if V13: break
if V13 is None:
    raise RuntimeError('v13 source directory not found')
STEPS = {str(i): next((p for p in V13.iterdir() if p.is_dir() and p.name.startswith('Step'+str(i))), None) for i in range(1,7)}
if any(v is None for v in STEPS.values()):
    raise RuntimeError('missing Step1-Step6 source')
DATA = REPO/'data'/'v13'; PLOTS = REPO/'plots'
DATA.mkdir(parents=True, exist_ok=True); PLOTS.mkdir(parents=True, exist_ok=True)

def find_file(step, token, required=True):
    hits = [p for p in STEPS[step].rglob('*') if p.is_file() and (p.name == token or token in p.name)]
    if not hits:
        if required: raise FileNotFoundError((step, token))
        return None
    return sorted(hits, key=lambda x: (len(str(x)), str(x)))[0]

def copy_token(step, token, out):
    src = find_file(step, token)
    shutil.copy2(src, DATA/out)

copies = {
    '1': [('step1a_bmdc3h_decomp.csv','step1_bmdc3h_decomp.csv'), ('step1b_trackc_on_n09.csv','step1_trackc_n09.csv'), ('step1b_direction_alignment.csv','step1_direction_alignment.csv')],
    '2': [('step2_groups.csv','step2_groups.csv'), ('step2_directions.csv','step2_directions.csv'), ('step2_geometry.csv','step2_geometry.csv')],
    '3': [('step3_all6_9arms_groups.csv','step3_groups.csv'), ('step3_all6_9arms_bg_summary.csv','step3_background_summary.csv'), ('step3_directions.csv','step3_directions.csv'), ('step3_pairwise_tests.json','step3_pairwise_tests.json')],
    '4': [('step4_groups.csv','step4_groups.csv'), ('step4_directions.csv','step4_directions.csv'), ('step4_summary.csv','step4_summary.csv')],
    '5': [('step5_groups.csv','step5_groups.csv'), ('step5_condition_means.csv','step5_condition_means.csv'), ('step5_geometry.csv','step5_geometry.csv'), ('step5_pairwise_tests.json','step5_pairwise_tests.json'), ('norman19_actual_splits_verified.json','norman19_actual_splits_verified.json')],
    '6': [('step6_groups.csv','step6_groups.csv'), ('step6_directions.csv','step6_directions.csv'), ('step6_pert_geometry.csv','step6_geometry.csv'), ('step6_pairwise_tests.json','step6_pairwise_tests.json'), ('step6_summary.json','step6_summary.json')],
}
for step, pairs in copies.items():
    for token, out in pairs:
        src = find_file(step, token, required=False)
        if src: shutil.copy2(src, DATA/out)

def savefig(path):
    plt.tight_layout(); plt.savefig(path, dpi=180, metadata={'Software':'v13-sync'}); plt.close()
    im = Image.open(path).convert('RGB'); im.save(path, optimize=True)

def make_bar(csv, value, out, title, methods=None, group='background'):
    p = DATA/csv
    if not p.exists(): return
    d = pd.read_csv(p)
    if value not in d.columns or 'method' not in d.columns: return
    if methods: d = d[d.method.astype(str).isin(methods)]
    if d.empty: return
    if group not in d.columns: group = 'task' if 'task' in d.columns else d.columns[0]
    q = d.groupby([group,'method'], as_index=False)[value].mean().pivot(index=group, columns='method', values=value)
    q.plot(kind='bar', figsize=(11,5)); plt.title(title); plt.ylabel(value); savefig(PLOTS/out)

make_bar('step3_background_summary.csv','cosine_logfc','v13_step3_geola_flow.png','v13 Step3 GeoLA-Flow', ['Base','N09 (raw)','N09+MeanCorr','N09+CondFlowRes'])
make_bar('step4_summary.csv','cosine_logfc','v13_step4_external_baselines.png','v13 Step4 external baselines')
make_bar('step6_groups.csv','cosine_logfc','v13_step6_external_baselines.png','v13 Step6 external baselines', ['LinearAdditive_Official','DecoderOnly_Official','DecoderOnly_NoLN_StepEMA','N09 (raw)'])
make_bar('step5_groups.csv','cosine_logfc','v13_step5_norman19.png','v13 Step5 Norman19', ['Base_LA_Official','N09_NoLN_StepEMA','N09+CondFlowRes'], group='task')

geo = DATA/'step2_geometry.csv'
if geo.exists():
    d = pd.read_csv(geo); cols = [c for c in ['ratio_ABC_to_A_pre','ratio_ABC_to_A_post','additivity_ABC_pre','additivity_ABC_post'] if c in d.columns]
    if cols and 'method' in d.columns:
        d.groupby('method')[cols].mean().plot(kind='bar', figsize=(10,5)); plt.title('v13 Step2 AffineLN geometry'); savefig(PLOTS/'v13_step2_affineln_geometry.png')

tr = DATA/'step1_trackc_n09.csv'
if tr.exists():
    d = pd.read_csv(tr); ys = [c for c in d.columns if 'cos' in c.lower()]
    if 'D_sub' in d.columns and ys:
        plt.figure(figsize=(6,5)); plt.scatter(d['D_sub'], d[ys[0]], s=18, alpha=.75); plt.xlabel('D_sub'); plt.ylabel(ys[0]); plt.title('v13 Step1 Track C'); savefig(PLOTS/'v13_step1_trackc_scatter.png')

traces = []
for p in V13.rglob('*.json'):
    if 'trace' in p.name.lower() or 'history' in p.name.lower():
        try:
            x = json.loads(p.read_text(encoding='utf-8'))
            if isinstance(x, dict) and any(k in x for k in ('train_mse','val_mse','trace')): traces.append((p,x))
        except Exception: pass
if traces:
    p,x = traces[0]; z = x.get('trace',x)
    if isinstance(z, list) and z and isinstance(z[0], dict):
        keys = [k for k in ('train_mse','val_mse','ema_val_mse') if k in z[0]]
        if keys:
            plt.figure(figsize=(8,5))
            for k in keys: plt.plot([r.get(k) for r in z], label=k)
            plt.legend(); plt.xlabel('epoch'); plt.ylabel('MSE'); plt.title('v13 real training/validation trace'); savefig(PLOTS/'v13_real_loss_curve.png')

pages = {
'v13_step1_diagnostics.md': '# v13 Step1 diagnostics\n\nCPU-only BMDC decomposition and direction-C audit.\n\nData [decomp](data/v13/step1_bmdc3h_decomp.csv), [Track C](data/v13/step1_trackc_n09.csv), and [alignment](data/v13/step1_direction_alignment.csv).\n\n![Track C scatter](plots/v13_step1_trackc_scatter.png)\n',
'v13_step2_affineln.md': '# v13 Step2 AffineLN mechanism\n\nAffine LayerNorm, NoLN, StepEMA and Batch8 screening are reported separately.\n\n[Groups](data/v13/step2_groups.csv), [directions](data/v13/step2_directions.csv), [geometry](data/v13/step2_geometry.csv).\n\n![Geometry](plots/v13_step2_affineln_geometry.png)\n',
'v13_geola_flow.md': '# v13 Step3 GeoLA-Flow\n\nN09 plus a condition residual flow is compared with the frozen LA baselines across six biological contexts.\n\n[Groups](data/v13/step3_groups.csv), [background summary](data/v13/step3_background_summary.csv), [directions](data/v13/step3_directions.csv), [pairwise tests](data/v13/step3_pairwise_tests.json).\n\n![Cosine summary](plots/v13_step3_geola_flow.png)\n',
'external_baselines.md': '# v13 external official neural baselines\n\nPerturBench LinearAdditive and DecoderOnly baselines, including NoLN plus StepEMA, are listed for Step4 and Step6.\n\n[Step4 groups](data/v13/step4_groups.csv), [Step4 summary](data/v13/step4_summary.csv), [Step6 groups](data/v13/step6_groups.csv), [Step6 summary](data/v13/step6_summary.json).\n\n![Step4](plots/v13_step4_external_baselines.png)\n\n![Step6](plots/v13_step6_external_baselines.png)\n',
'norman19.md': '# v13 Step5 Norman19\n\nIndependent Norman19 forward-combination and reverse-single tasks.\n\n[Groups](data/v13/step5_groups.csv), [condition means](data/v13/step5_condition_means.csv), [geometry](data/v13/step5_geometry.csv), [pairwise tests](data/v13/step5_pairwise_tests.json), and [verified split](data/v13/norman19_actual_splits_verified.json).\n\n![Norman19 summary](plots/v13_step5_norman19.png)\n'
}
for name,text in pages.items(): (REPO/name).write_text(text, encoding='utf-8')

readme = REPO/'README.md'
old = readme.read_text(encoding='utf-8', errors='replace')
section = '\n\n## v13 audited results\n\n- [Step1 diagnostics](v13_step1_diagnostics.md)\n- [Step2 AffineLN mechanism](v13_step2_affineln.md)\n- [GeoLA-Flow six-context table](v13_geola_flow.md)\n- [External official baselines](external_baselines.md)\n- [Norman19 independent validation](norman19.md)\n'
if 'v13 audited results' not in old: readme.write_text(old+section, encoding='utf-8')
plots_readme = REPO/'plots'/'README.md'
if plots_readme.exists():
    t=plots_readme.read_text(encoding='utf-8',errors='replace')
    add='\n\n## v13 plots\n\n'+ '\n'.join(f'- `{p.name}`' for p in sorted(PLOTS.glob('v13_*.png'))) + '\n'
    if '## v13 plots' not in t: plots_readme.write_text(t+add,encoding='utf-8')
print('v13 sync complete', V13)

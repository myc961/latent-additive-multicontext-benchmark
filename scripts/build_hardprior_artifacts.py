from pathlib import Path
import json, math, sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
csvp=ROOT/'hardprior_groups.csv'
if not csvp.exists(): raise SystemExit('hardprior_groups.csv missing')
df=pd.read_csv(csvp)
need={'dataset','fold','seed','method','cosine_logfc','rmse','mmd_pca','same_r','win_public_mean'}
missing=need-set(df.columns)
if missing: raise SystemExit(f'missing columns {sorted(missing)}')
plots=ROOT/'plots'; plots.mkdir(exist_ok=True)
# paired scatter, one panel per dataset, same fold/seed Base vs methods
base=df[df.method=='Base'][['dataset','fold','seed','cosine_logfc']].rename(columns={'cosine_logfc':'base_cos'})
wide=df.merge(base,on=['dataset','fold','seed'],how='inner')
fig,axs=plt.subplots(1,2,figsize=(12,5),dpi=180)
for ax,(ds,g) in zip(axs,wide.groupby('dataset')):
    for m,color in [('Clean-HardPrior-ExtBio','#d98f25'),('HardPrior-Trainable-Reconstruction','#2ca58d')]:
        z=g[g.method==m]
        ax.scatter(z.base_cos,z.cosine_logfc,s=28,alpha=.75,label=m,color=color,edgecolors='none')
    lo=min(g.base_cos.min(),g.cosine_logfc.min()); hi=max(g.base_cos.max(),g.cosine_logfc.max())
    ax.plot([lo,hi],[lo,hi],'k--',lw=1); ax.set_title(ds); ax.set_xlabel('Base Cosine logFC'); ax.set_ylabel('Method Cosine logFC'); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(plots/'scatter_HardPrior_Trainable_Reconstruction.png',bbox_inches='tight'); plt.close(fig)
# loss aggregation
hist=[]
for p in ROOT.glob('HardPrior-Trainable-Reconstruction/*/history.json'):
    for r in json.loads(p.read_text(encoding='utf-8')):
        r=dict(r); r['run']=p.parent.name; hist.append(r)
h=pd.DataFrame(hist)
if h.empty: raise SystemExit('history files missing')
h.to_csv(ROOT/'hardprior_train_history.csv',index=False,encoding='utf-8-sig')
agg=h.groupby('epoch')[['train_L_mse_sum','train_prior','val_L_mse_sum']].median().reset_index()
fig,ax=plt.subplots(figsize=(8,5),dpi=180); ax.plot(agg.epoch,agg.train_L_mse_sum,label='train MSE',color='#1f77b4'); ax.plot(agg.epoch,agg.val_L_mse_sum,label='validation MSE',color='#d62728'); ax.set_xlabel('Epoch'); ax.set_ylabel('Loss'); ax.set_title('HardPrior-Trainable-Reconstruction loss'); ax.legend(); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(plots/'hardprior_trainable_loss.png',bbox_inches='tight'); plt.close(fig)
# summary deltas
rows=[]
for ds,g in df.groupby('dataset'):
    b=g[g.method=='Base'].set_index(['fold','seed']);
    for m in ['Clean-HardPrior-ExtBio','HardPrior-Trainable-Reconstruction']:
        z=g[g.method==m].set_index(['fold','seed']); j=z.join(b,lsuffix='_method',rsuffix='_base')
        rows.append({'dataset':ds,'method':m,'groups':len(j),'cosine':j.cosine_logfc_method.mean(),'delta_cosine':(j.cosine_logfc_method-j.cosine_logfc_base).mean(),'rmse':j.rmse_method.mean(),'delta_rmse':(j.rmse_method-j.rmse_base).mean(),'mmd_pca':j.mmd_pca_method.mean(),'same_r':j.same_r_method.mean(),'win_public_mean':j.win_public_mean_method.sum()})
pd.DataFrame(rows).to_csv(ROOT/'hardprior_summary_table.csv',index=False,encoding='utf-8-sig')
# report
summary=json.loads((ROOT/'hardprior_summary.json').read_text(encoding='utf-8')) if (ROOT/'hardprior_summary.json').exists() else {}
text=['# HardPrior-Trainable-Reconstruction','', 'This method is a separately evaluated trainable reconstruction of the historical Clean-HardPrior control. Clean-HardPrior remains frozen and is not mixed with the new training run.','', '## Protocol','', '- Eight frozen folds, three seeds (314, 2718, 51735).','- All Base parameters are updated by visible-condition reconstruction MSE plus the prior regularizer. No extra module is added.','- The static STRING v12 prior is read from the frozen prior file. Test, pool, hidden-target and other-test arrays are excluded from fitting and early stopping.','- Best epoch uses validation MSE only.','', '## Results','', '| Dataset | Method | Groups | Cosine | ΔCos vs Base | RMSE | ΔRMSE | MMD PCA | same_r | win_public_mean |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for _,r in pd.DataFrame(rows).iterrows(): text.append(f"| {r.dataset} | {r.method} | {int(r.groups)} | {r.cosine:.6f} | {r.delta_cosine:+.6f} | {r.rmse:.6f} | {r.delta_rmse:+.6f} | {r.mmd_pca:.6f} | {r.same_r:.6f} | {int(r.win_public_mean)} |")
text += ['', '## Evidence files','', '- `hardprior_train_history.csv` contains the per-run loss traces.','- `plots/hardprior_trainable_loss.png` is the median real train/validation curve across runs.','- `plots/scatter_HardPrior_Trainable_Reconstruction.png` is the paired scatter against Base.','- `hardprior_groups.csv` contains every fold/seed/method row including negative examples.','', '## Audit boundary','', json.dumps(summary,ensure_ascii=False,indent=2)]
(ROOT/'HardPrior_Trainable_Reconstruction_report.md').write_text('\n'.join(text),encoding='utf-8')
print(json.dumps({'rows':len(df),'history_rows':len(h)},ensure_ascii=False))

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
R=Path(__file__).resolve().parents[1]; D=R/'data'/'v13'; P=R/'plots'
def done(path):
    plt.tight_layout(); plt.savefig(path,dpi=180,metadata={'Software':'v13-sync'}); plt.close(); Image.open(path).convert('RGB').save(path,optimize=True)
def sc(csv,a,b,out,title):
    f=D/csv
    if not f.exists(): return False
    d=pd.read_csv(f)
    if not {'method','cosine_logfc'} <= set(d.columns): return False
    ids=[x for x in ['background','fold','seed','direction','task','condition'] if x in d.columns]
    if not ids: ids=[x for x in d.columns if x not in {'method','cosine_logfc'}][:1]
    q=d[d.method.astype(str).isin([a,b])].pivot_table(index=ids,columns='method',values='cosine_logfc',aggfunc='mean').dropna()
    if a not in q or b not in q or q.empty: return False
    plt.figure(figsize=(6,5)); plt.scatter(q[a],q[b],s=20,alpha=.75); lo=min(q[a].min(),q[b].min()); hi=max(q[a].max(),q[b].max()); plt.plot([lo,hi],[lo,hi],'k--',lw=1); plt.xlabel(a); plt.ylabel(b); plt.title(title); done(P/out); return True
made=[]
for args in [('step3_groups.csv','N09+MeanCorr','N09+CondFlowRes','v13_step3_geola_flow_scatter.png','GeoLA-Flow paired scatter'),('step4_groups.csv','DecoderOnly_Official','DecoderOnly_NoLN_StepEMA','v13_step4_decoder_scatter.png','DecoderOnly NoLN paired scatter'),('step5_groups.csv','N09_NoLN_StepEMA','N09+CondFlowRes','v13_step5_norman19_scatter.png','Norman19 GeoLA-Flow paired scatter'),('step6_groups.csv','DecoderOnly_Official','DecoderOnly_NoLN_StepEMA','v13_step6_decoder_scatter.png','Step6 DecoderOnly NoLN paired scatter'),('step2_groups.csv','C_AffineLN_StepEMA','N09_StepEMA_NoLN_PertEnc','v13_step2_affineln_scatter.png','AffineLN mechanism paired scatter')]:
    if sc(*args): made.append(args[3])
for page,plot in [('v13_geola_flow.md','v13_step3_geola_flow_scatter.png'),('external_baselines.md','v13_step4_decoder_scatter.png'),('norman19.md','v13_step5_norman19_scatter.png'),('external_baselines.md','v13_step6_decoder_scatter.png'),('v13_step2_affineln.md','v13_step2_affineln_scatter.png')]:
    p=R/page; t=p.read_text(encoding='utf-8'); line=f'\n![Paired scatter](plots/{plot})\n'
    if plot in made and plot not in t: p.write_text(t+line,encoding='utf-8')
pr=R/'plots'/'README.md'; t=pr.read_text(encoding='utf-8'); lines='\n'.join(f'![{x}](%s)'%x for x in made)+'\n';
if made and not all(x in t for x in made): pr.write_text(t+'\n'+lines,encoding='utf-8')
print('scatter',made)

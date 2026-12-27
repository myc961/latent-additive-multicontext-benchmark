from pathlib import Path
import json, shutil, pandas as pd
EXP=Path(r'E:\virtual organ\工作文件_20260927\纯原版LA_v2_主线v13_顶刊冲刺\HardPrior_Trainable')
REPO=Path(r'E:\virtual organ\工作文件_20260927\六背景GitHub发布_20261227\repo')
df=pd.read_csv(EXP/'hardprior_summary_table.csv')
summary=json.loads((EXP/'hardprior_summary.json').read_text(encoding='utf-8'))
# copy data and scripts, preserving existing files
for name in ['hardprior_groups.csv','hardprior_summary.json','hardprior_train_history.csv','hardprior_summary_table.csv','train_summary.json','gate_audit.json','audit_hook_summary.json']:
    shutil.copy2(EXP/name, REPO/'data'/name)
for name in ['run_hardprior_trainable_gpu.py','run_hardprior_eval_cpu.py','build_hardprior_artifacts.py','sync_hardprior_to_repo.py']:
    shutil.copy2(EXP/name, REPO/'scripts'/name)
(REPO/'plots').mkdir(exist_ok=True); (REPO/'byloss'/'plots').mkdir(parents=True,exist_ok=True)
shutil.copy2(EXP/'plots'/'scatter_HardPrior_Trainable_Reconstruction.png', REPO/'plots'/'scatter_HardPrior_Trainable_Reconstruction.png')
shutil.copy2(EXP/'plots'/'hardprior_trainable_loss.png', REPO/'byloss'/'plots'/'hardprior_trainable_loss.png')
# filled method page
rows=[]
for ds in ['GSE90063','GSE211862']:
    b=df[(df.dataset==ds)&(df.method=='Clean-HardPrior-ExtBio')].iloc[0]
    t=df[(df.dataset==ds)&(df.method=='HardPrior-Trainable-Reconstruction')].iloc[0]
    base = float(summary['subsets'][f'{ds}_4fold']['Base']['cosine_logfc'])
    base_rm = float(summary['subsets'][f'{ds}_4fold']['Base']['rmse'])
    base_mmd = float(summary['subsets'][f'{ds}_4fold']['Base']['mmd_pca'])
    base_sr = float(summary['subsets'][f'{ds}_4fold']['Base']['same_r'])
    rows.append((ds,base,b.cosine,t.cosine,t.delta_cosine,base_rm,b.rmse,t.rmse,t.delta_rmse,base_mmd,b.mmd_pca,t.mmd_pca,base_sr,b.same_r,t.same_r,int(b.win_public_mean),int(t.win_public_mean)))
page=['# HardPrior-Trainable-Reconstruction','', '[返回首页](../README.md) · [Clean-HardPrior 原页](TrackA-SoftVeto.md#hard-prior) · [方法与出处](../sources.md) · [数据与复算](../data/README.md)','', '> 这是独立的可训练重构实验。原 `Clean-HardPrior-ExtBio` 页面与图片保留为静态对照，本页不覆盖、不混算原结果。','', '## 方法介绍','', '该方法使用冻结 STRING v12 先验作为训练可见条件的正则项，更新原版 LatentAdditive Base 的全部参数。没有新增网络模块。训练主损失为原版可见条件重建 MSE，另加 `5.0 × 0.5 × prior_loss`。训练、验证和早停只使用可见 train/val 条件。隐藏靶点、test、pool、other_test 不参与先验、门控、选轮或指标计算。','', '公开 Clean-HardPrior 没有提供足以逐位重现其内部 forward、alpha 和逐折门控的完整源码，因此本实验明确命名为 `Reconstruction`，不声称与原实现逐位相同。','', '### 训练口径','', '- 8 个冻结方向，3 个种子 `[314, 2718, 51735]`，共 24 个 GPU 训练组。','- `max_epochs=500`，`patience=50`，Adam `lr=3e-4`，`weight_decay=1e-8`。','- 训练记录：[`data/hardprior_train_history.csv`](../data/hardprior_train_history.csv)。','- CPU 官方评测：72 行，Base、同折 Clean-HardPrior、HardPrior-Trainable 三臂。','', '## 同折官方结果','', '| 数据集 | Base Cosine | Clean Cosine | Trainable Cosine | ΔCos vs Base | Base RMSE | Clean RMSE | Trainable RMSE | ΔRMSE vs Base | Base MMD | Clean MMD | Trainable MMD | Trainable same_r | Clean win_public | Trainable win_public |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for r in rows:
    ds,bc,cc,tc,dc,br,cr,tr,dr,bm,cm,tm,bs,cs,ts,cw,tw=r
    page.append(f'| {ds} | {bc:.6f} | {cc:.6f} | {tc:.6f} | {dc:+.6f} | {br:.6f} | {cr:.6f} | {tr:.6f} | {dr:+.6f} | {bm:.6f} | {cm:.6f} | {tm:.6f} | {ts:.6f} | {cw} | {tw} |')
page += ['', '### 逐方向反例','', '- GSE90063 同折结果中 Trainable 的平均 ΔCos 为 `-0.007441`，7/12 组胜出。','- GSE211862 同折结果中 Trainable 的平均 ΔCos 为 `-0.164318`，12/12 组低于 Base，RMSE `+0.055151`。该失败被完整保留。','- Clean-HardPrior 同折控制也在 GSE211862 下降 `-0.079840`。这与历史 24 方向汇总中的静态 Clean 结果不同，原因是本页只报告相同 8 折×3种子配对口径，不能把不同样本口径混在一起。','', '## 历史 Clean-HardPrior 结果（单独封存）','', '历史 GitHub 页面保留的原始全量汇总是 GSE90063 `ΔCos +0.014609`、GSE211862 `ΔCos -0.066434`。它不是本次 8 折重评结果。','', '<a id="figures"></a>## 配对散点图','', '![HardPrior paired scatter](../plots/scatter_HardPrior_Trainable_Reconstruction.png)','', '<a id="curves"></a>## 真实训练与验证损失','', '![HardPrior train validation loss](../byloss/plots/hardprior_trainable_loss.png)','', '曲线来自 24 个训练组的 `history.json`，图中绘制每轮跨组中位数。Clean-HardPrior 没有重训，因此继续保留原页的零训练诊断图，不把它改写成训练曲线。','', '## 审计状态','', '| 检查项 | 结果 |','|---|---|','| GPU 训练组 | 24/24 |','| CPU 评测行 | 72/72 |','| audit denied | 0 |','| train/val 靶点泄漏 | 0，硬断言通过 |','| CUDA 峰值 | 55,221,760 bytes |','| debugpy | 未安装，记录为 false，未伪造为 true |','| GPU 锁 | 训练结束释放 |','| 结果真实性 | 失败结果与最差方向保留，未删行 |','', '## 证据文件','', '- [`data/hardprior_groups.csv`](../data/hardprior_groups.csv)','- [`data/hardprior_summary.json`](../data/hardprior_summary.json)','- [`data/gate_audit.json`](../data/gate_audit.json)','- [`scripts/run_hardprior_trainable_gpu.py`](../scripts/run_hardprior_trainable_gpu.py)','- [`scripts/run_hardprior_eval_cpu.py`](../scripts/run_hardprior_eval_cpu.py)']
(REPO/'methods'/'HardPrior-Trainable-Reconstruction.md').write_text('\n'.join(page)+'\n',encoding='utf-8')
# sources link and description
src=(REPO/'sources.md').read_text(encoding='utf-8')
src=src.replace('合计 **35 篇 `methods/*.md`**','合计 **36 篇 `methods/*.md`**')
row='| [HardPrior-Trainable-Reconstruction](methods/HardPrior-Trainable-Reconstruction.md) | v13 可训练先验受控实验（8折×3种子，双库同折 CPU 评测） | ② 潜空间硬先验正则（训练可见条件） | 0 新模块，更新原版 Base 全参数 | 是（训练后参数与推理期先验插值） | [漏洞二 · 减法失效](diagnostics/target-specificity.md) | [散点图](methods/HardPrior-Trainable-Reconstruction.md#figures) · [训练/验证损失](methods/HardPrior-Trainable-Reconstruction.md#curves) |'
if 'methods/HardPrior-Trainable-Reconstruction.md' not in src:
    marker='| [TrackA 无污染硬否决 / 硬先验](methods/TrackA-SoftVeto.md)'
    idx=src.find(marker)
    if idx<0: marker='| [TrackA 无污染软否决 / 硬先验](methods/TrackA-SoftVeto.md)'; idx=src.find(marker)
    if idx>=0:
        end=src.find('\n',idx); src=src[:end+1]+row+'\n'+src[end+1:]
    else: src += '\n'+row+'\n'
(REPO/'sources.md').write_text(src,encoding='utf-8')
# README add concise link
readme=(REPO/'README.md').read_text(encoding='utf-8')
section='''\n## v13 HardPrior-Trainable 受控实验\n\n[HardPrior-Trainable-Reconstruction 方法详情](methods/HardPrior-Trainable-Reconstruction.md) 单独报告 8 折×3 种子训练、同折 Base/Clean/Trainable CPU 配对结果、真实训练/验证损失曲线和配对散点图。原 [Clean-HardPrior 静态页面](methods/TrackA-SoftVeto.md#hard-prior) 与原结果图保持不变。\n'''
if 'v13 HardPrior-Trainable' not in readme: readme += section
(REPO/'README.md').write_text(readme,encoding='utf-8')
# figure indexes and data index
pp=(REPO/'plots'/'README.md').read_text(encoding='utf-8')
if 'scatter_HardPrior_Trainable_Reconstruction.png' not in pp: pp += '\n- [HardPrior-Trainable paired scatter](scatter_HardPrior_Trainable_Reconstruction.png)\n'
(REPO/'plots'/'README.md').write_text(pp,encoding='utf-8')
bp=(REPO/'byloss'/'plots'/'README.md').read_text(encoding='utf-8')
if 'hardprior_trainable_loss.png' not in bp: bp += '\n- [HardPrior-Trainable train/validation loss](hardprior_trainable_loss.png)\n'
(REPO/'byloss'/'plots'/'README.md').write_text(bp,encoding='utf-8')
dp=(REPO/'data'/'README.md').read_text(encoding='utf-8')
if 'hardprior_groups.csv' not in dp: dp += '\n- [HardPrior-Trainable groups](hardprior_groups.csv) · [summary](hardprior_summary.json) · [loss history](hardprior_train_history.csv)\n'
(REPO/'data'/'README.md').write_text(dp,encoding='utf-8')
# verify count expectations
vp=(REPO/'verify.py').read_text(encoding='utf-8')
vp=vp.replace('Expected 35 methods/*.md pages, got {len(method_pages)}','Expected 36 methods/*.md pages, got {len(method_pages)}').replace('assert len(method_pages) == 35','assert len(method_pages) == 36').replace('assert len(current_plots) == 40','assert len(current_plots) == 41').replace('got {len(current_plots)}','got {len(current_plots)}').replace('assert len(all_plots) == 51','assert len(all_plots) == 52').replace('assert len(all_byloss) == 43','assert len(all_byloss) == 44').replace('f"40/40 current + 11/11 legacy plots/ PNGs, 43/43 byloss/plots/ PNGs, 27/27 screening.md links, 35/35 sources.md links"','f"41/41 current + 11/11 legacy plots/ PNGs, 44/44 byloss/plots/ PNGs, 27/27 screening.md links, 36/36 sources.md links"')
(REPO/'verify.py').write_text(vp,encoding='utf-8')
print(json.dumps({'repo':str(REPO),'new_method':True,'rows':len(df),'plots_added':2},ensure_ascii=False))

# 全部配对散点图与总览图索引（共 40 张高清 PNG）

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [散点图索引](../plots/README.md) · [损失曲线索引](../byloss/plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

本页汇总 `plots/` 目录下全部 **40 张高清 PNG**（5 张总览/专题诊断图 + 11 张正式方法配对散点图 + 24 张 v12 初筛候选配对散点图）。每张散点图均带 `y=x` 参照线、占优侧底色、胜率统计与最差反例点标注；全部真实训练/验证损失曲线与零训练诊断图见 [损失曲线索引](../byloss/plots/README.md)。

## 一、快速索引表

| 序号 | 结果图标题 | 所属方法 / 专题页 | 直接查看 | 裁定与要点 |
|---:|---|---|---|---|
| 1 | 2×2 因子消融与潜空间几何修复 | [漏洞一诊断](../diagnostics/pert-encoder-layernorm.md#figures) · [N09 详情页](../methods/N09.md#figures) | [原图 PNG](factorial_2x2_n09.png) | 主 24 向 576 组 NoLN × StepEMA 超加性协同与 3:1 范数比/可加误差修复。 |
| 2 | 六背景 84 方向 N09 vs Base 泛化实测 | [六背景全景](../contexts6.md#figures) · [N09 详情页](../methods/N09.md#figures) | [原图 PNG](contexts6_n09_vs_base.png) | N09 在 68/84 方向提升 Cosine、6/6 背景降低 RMSE，同时披露 BMDC 3h 反例。 |
| 3 | 六背景单细胞分布保真对比 | [漏洞三诊断](../diagnostics/within-batch-variance.md#figures) · [Stage2_CondFlowRes](../methods/Stage2-CondFlowRes.md#figures) | [原图 PNG](contexts6_condflow_dist.png) | Stage2_CondFlowRes vs MeanCorr vs LA+FMM vs Base 四项单细胞分布指标对比。 |
| 4 | 方向 C 零训练失败预警（84 方向） | [漏洞二诊断](../diagnostics/target-specificity.md#figures) · [六背景全景](../contexts6.md#trackc) | [原图 PNG](track_c_warning_84dirs.png) | D_sub / D_tri 跨 6 背景稳健预警失败方向，背景内分析严格证伪 R_BC 辛普森悖论。 |
| 5 | v12 Cosine 初筛漏斗 27 项全记录 | [初筛漏斗页](../screening.md#figures) | [原图 PNG](screening_funnel_v12.png) | 旧 4 折×2 种子门控假阳性（M11e）与 8 折×3 种子硬门控全量过线（N09）对比。 |
| 6 | 原版 LA（Base_Sealed） 配对散点图 | [原版 LA（Base_Sealed）](../methods/Base.md#figures) | [原图 PNG](scatter_Base.png) | BASELINE_SEALED（共同封存基线） |
| 7 | N09 NoLN＋StepEMA 配对散点图 | [N09 NoLN＋StepEMA](../methods/N09.md#figures) | [原图 PNG](scatter_N09.png) | PASS_GATE_AND_FULL_6CTX（主两库 + 4 新背景 68/84 方向胜出，唯一通过全量与跨背景泛化的主干方案） |
| 8 | N09a 仅去扰动 LN 配对散点图 | [N09a 仅去扰动 LN](../methods/N09a.md#figures) | [原图 PNG](scatter_N09a.png) | ABLATION_ARM_PASS（2×2 结构主效应显著驱动 RMSE↓ 与几何修复，需与 StepEMA 协同） |
| 9 | N06 StepEMA 配对散点图 | [N06 StepEMA](../methods/N06.md#figures) | [原图 PNG](scatter_N06.png) | PASS_GATE_TO_STAGE4 / ABLATION_ARM（硬门控首个过线；全量证实在双库不均衡，作 2×2 优化对照臂） |
| 10 | M11e Decoder-Muon 配对散点图 | [M11e Decoder-Muon](../methods/M11e.md#figures) | [原图 PNG](scatter_M11e.png) | PASS_OLD_GATE_FAIL_FULL144（Stage 3 全量 144 组判定 FAIL_GATE） |
| 11 | Stage2_CondFlowRes 配对散点图 | [Stage2_CondFlowRes](../methods/Stage2-CondFlowRes.md#figures) | [原图 PNG](scatter_Stage2_CondFlowRes.png) | PASS_DIST_6CTX（6/6 背景 var_r 与 cov Fro 全面优于 MeanCorr 与 LA+FMM，且均值指标零退步） |
| 12 | LA＋FMM 配对散点图 | [LA＋FMM](../methods/LA-FMM.md#figures) | [原图 PNG](scatter_LA_FMM.png) | BASELINE_OUTPERFORMED（6/6 背景严重欠离散，全面落后于 Stage2_CondFlowRes 与 MeanCorr） |
| 13 | Linear-Ridge / DirectSub / Ctrl-Only 配对散点图 | [Linear-Ridge / DirectSub / Ctrl-Only](../methods/Linear-Ridge.md#figures) | [原图 PNG](scatter_Linear_Ridge.png) | EXTERNAL_BASELINE（证实 LA 主干在 6/6 背景全基因方向显著超越线性基线，同时披露 24h/72h RMSE 局部边界） |
| 14 | TrackA 无污染软否决 / 硬先验 配对散点图 | [TrackA 无污染软否决 / 硬先验](../methods/TrackA-SoftVeto.md#figures) | [原图 PNG](scatter_TrackA_SoftVeto.png) | SPLIT_DUAL_BENCHMARK（静态先验双库反向；软否决可止损但无法双库双正） |
| 15 | 09 中心化 Sinkhorn 配对散点图 | [09 中心化 Sinkhorn](../methods/09.md#figures) | [原图 PNG](scatter_09.png) | COMPLETED_NO_DUAL_GAIN（工程验收通过，但 GSE90063 四项全退且未缓解方差坍缩） |
| 16 | 10 纯 Monge Gap* 配对散点图 | [10 纯 Monge Gap*](../methods/10.md#figures) | [原图 PNG](scatter_10.png) | GATE_FAILED_MARGINAL_ERROR（固定 16 步 144/144 组边缘误差超限，双库 Cosine/RMSE 退步） |
| 17 | M01（M01_CIPHER_FDT）门控配对散点图 | [M01](../methods/M01.md#figures) | [原图 PNG](scatter_M01.png) | FAIL（仅初筛门控淘汰：GSE90063 微跌 -0.000726，GSE211862 零增益） |
| 18 | M02（M02_GenePT_STRING_LOO_Alpha）门控配对散点图 | [M02](../methods/M02.md#figures) | [原图 PNG](scatter_M02.png) | FAIL（仅初筛门控淘汰：GSE90063 零增益，GSE211862 退步 -0.007975） |
| 19 | M03（M03_Zo1_KernelHead）门控配对散点图 | [M03](../methods/M03.md#figures) | [原图 PNG](scatter_M03.png) | FAIL（仅初筛门控淘汰：几乎零增益或微跌） |
| 20 | M04（M04_Meta_6to1_Episodic）门控配对散点图 | [M04](../methods/M04.md#figures) | [原图 PNG](scatter_M04.png) | FAIL（Batch 2 v2 初筛淘汰：双库均负于 Base_Fresh） |
| 21 | M05（M05_PB_LogFC_Align）门控配对散点图 | [M05](../methods/M05.md#figures) | [原图 PNG](scatter_M05.png) | FAIL（Batch 2 v2 初筛淘汰：双库显著退步） |
| 22 | M06（M06_GLS_CondBalance）门控配对散点图 | [M06](../methods/M06.md#figures) | [原图 PNG](scatter_M06.png) | FAIL（Batch 2 v2 初筛淘汰：GSE90063 退步 -0.0201，GSE211862 退步 -0.0094） |
| 23 | M07（M07_Algebraic_Closure）门控配对散点图 | [M07](../methods/M07.md#figures) | [原图 PNG](scatter_M07.png) | FAIL（Batch 2 v2 严重退化淘汰：-0.1929 / -0.2420） |
| 24 | M08（M08_DRIFT_SplitCell）门控配对散点图 | [M08](../methods/M08.md#figures) | [原图 PNG](scatter_M08.png) | FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0139） |
| 25 | M09（M09_ZeroAnchor_DeltaDec）门控配对散点图 | [M09](../methods/M09.md#figures) | [原图 PNG](scatter_M09.png) | FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0147） |
| 26 | M10（M10_Sinkhorn_OT_Pairing）门控配对散点图 | [M10](../methods/M10.md#figures) | [原图 PNG](scatter_M10.png) | FAIL（Batch 3 初筛淘汰：双库均负，GSE211862 退步 -0.0447） |
| 27 | M11（M11_Muon_Spectral）门控配对散点图 | [M11](../methods/M11.md#figures) | [原图 PNG](scatter_M11.png) | ADVANCE_TO_B4（Batch 3 初筛通过并进入 Batch 4 官方对齐拆分；后续全量线 M11e 证伪） |
| 28 | M12（M12_ASAM_SWA）门控配对散点图 | [M12](../methods/M12.md#figures) | [原图 PNG](scatter_M12.png) | FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0155） |
| 29 | M11a（M11a_Muon_DecEncOnly）门控配对散点图 | [M11a](../methods/M11a.md#figures) | [原图 PNG](scatter_M11a.png) | FAIL（Batch 4 v2 淘汰：GSE90063 胜率仅 1/4） |
| 30 | M11c（M11c_Muon_SWA）门控配对散点图 | [M11c](../methods/M11c.md#figures) | [原图 PNG](scatter_M11c.png) | PASS_OLD_GATE（仅旧 4 折过线；因同线 M11e 全量证伪与重训基线偏移，未送全量） |
| 31 | N01（N01_GEARS_GraphProp）门控配对散点图 | [N01](../methods/N01.md#figures) | [原图 PNG](scatter_N01.png) | FAIL（Batch 5 v2 硬门控淘汰：GSE211862 暴跌 -0.0805） |
| 32 | N02（N02_PertMix_Hypercube）门控配对散点图 | [N02](../methods/N02.md#figures) | [原图 PNG](scatter_N02.png) | FAIL（Batch 5 v2 硬门控淘汰：双库均负，GSE211862 -0.0357） |
| 33 | N03（N03_CosineLR_EMA）门控配对散点图 | [N03](../methods/N03.md#figures) | [原图 PNG](scatter_N03.png) | FAIL（Batch 5 v2 硬门控淘汰：轮级 0.995 EMA 滞后与早停欠拟合导致双库暴跌） |
| 34 | N04（N04_SafeDecMuon_EMA）门控配对散点图 | [N04](../methods/N04.md#figures) | [原图 PNG](scatter_N04.png) | FAIL（Batch 5 v2 严重发散淘汰：-0.3592 / -0.6718，彻底终止 Muon 线） |
| 35 | N05（N05_ZeroOrigin_PertCenter）门控配对散点图 | [N05](../methods/N05.md#figures) | [原图 PNG](scatter_N05.png) | FAIL（Batch 6 硬门控淘汰：GSE90063 负值且双库 RMSE 恶化） |
| 36 | N07（N07_CleanPert_AdamW）门控配对散点图 | [N07](../methods/N07.md#figures) | [原图 PNG](scatter_N07.png) | FAIL（Batch 6 硬门控淘汰：双库均负，GSE211862 -0.0396） |
| 37 | N08（N08_PseudoHuber_Recon）门控配对散点图 | [N08](../methods/N08.md#figures) | [原图 PNG](scatter_N08.png) | FAIL（Batch 6 硬门控淘汰：双库大幅退步 -0.0523 / -0.0843） |
| 38 | N10（N10_ScheduleFree_Adam）门控配对散点图 | [N10](../methods/N10.md#figures) | [原图 PNG](scatter_N10.png) | INCIDENT_ZERO_GRAD_BUG（实现事故：opt=None 分支漏调 zero_grad，结果不作为方法学术否定） |
| 39 | N11（N11_StepEMA_MultiCtrl_K4）门控配对散点图 | [N11](../methods/N11.md#figures) | [原图 PNG](scatter_N11.png) | FAIL（Batch 7 硬门控淘汰：双库均弱于 N06 且 RMSE 升高） |
| 40 | N12（N12_StepEMA_InputGeneDrop）门控配对散点图 | [N12](../methods/N12.md#figures) | [原图 PNG](scatter_N12.png) | FAIL（Batch 7 硬门控淘汰：GSE211862 显著弱于 N06，远逊于同批 N09） |

## 二、总览与专题诊断图（5 张）

### 2×2 因子消融与潜空间几何修复

所属页面：[漏洞一诊断](../diagnostics/pert-encoder-layernorm.md#figures) · [N09 详情页](../methods/N09.md#figures) · [放大图](factorial_2x2_n09.png)

主 24 向 576 组 NoLN × StepEMA 超加性协同与 3:1 范数比/可加误差修复。

![2×2 因子消融与潜空间几何修复](factorial_2x2_n09.png)

### 六背景 84 方向 N09 vs Base 泛化实测

所属页面：[六背景全景](../contexts6.md#figures) · [N09 详情页](../methods/N09.md#figures) · [放大图](contexts6_n09_vs_base.png)

N09 在 68/84 方向提升 Cosine、6/6 背景降低 RMSE，同时披露 BMDC 3h 反例。

![六背景 84 方向 N09 vs Base 泛化实测](contexts6_n09_vs_base.png)

### 六背景单细胞分布保真对比

所属页面：[漏洞三诊断](../diagnostics/within-batch-variance.md#figures) · [Stage2_CondFlowRes](../methods/Stage2-CondFlowRes.md#figures) · [放大图](contexts6_condflow_dist.png)

Stage2_CondFlowRes vs MeanCorr vs LA+FMM vs Base 四项单细胞分布指标对比。

![六背景单细胞分布保真对比](contexts6_condflow_dist.png)

### 方向 C 零训练失败预警（84 方向）

所属页面：[漏洞二诊断](../diagnostics/target-specificity.md#figures) · [六背景全景](../contexts6.md#trackc) · [放大图](track_c_warning_84dirs.png)

D_sub / D_tri 跨 6 背景稳健预警失败方向，背景内分析严格证伪 R_BC 辛普森悖论。

![方向 C 零训练失败预警（84 方向）](track_c_warning_84dirs.png)

### v12 Cosine 初筛漏斗 27 项全记录

所属页面：[初筛漏斗页](../screening.md#figures) · [放大图](screening_funnel_v12.png)

旧 4 折×2 种子门控假阳性（M11e）与 8 折×3 种子硬门控全量过线（N09）对比。

![v12 Cosine 初筛漏斗 27 项全记录](screening_funnel_v12.png)

## 三、正式验收 / 外部基线方法配对散点图（11 张）

### 原版 LA（Base_Sealed） 配对散点图

所属页面：[原版 LA（Base_Sealed）](../methods/Base.md#figures) · [放大图](scatter_Base.png)

BASELINE_SEALED（共同封存基线）

![原版 LA（Base_Sealed） 配对散点图](scatter_Base.png)

### N09 NoLN＋StepEMA 配对散点图

所属页面：[N09 NoLN＋StepEMA](../methods/N09.md#figures) · [放大图](scatter_N09.png)

PASS_GATE_AND_FULL_6CTX（主两库 + 4 新背景 68/84 方向胜出，唯一通过全量与跨背景泛化的主干方案）

![N09 NoLN＋StepEMA 配对散点图](scatter_N09.png)

### N09a 仅去扰动 LN 配对散点图

所属页面：[N09a 仅去扰动 LN](../methods/N09a.md#figures) · [放大图](scatter_N09a.png)

ABLATION_ARM_PASS（2×2 结构主效应显著驱动 RMSE↓ 与几何修复，需与 StepEMA 协同）

![N09a 仅去扰动 LN 配对散点图](scatter_N09a.png)

### N06 StepEMA 配对散点图

所属页面：[N06 StepEMA](../methods/N06.md#figures) · [放大图](scatter_N06.png)

PASS_GATE_TO_STAGE4 / ABLATION_ARM（硬门控首个过线；全量证实在双库不均衡，作 2×2 优化对照臂）

![N06 StepEMA 配对散点图](scatter_N06.png)

### M11e Decoder-Muon 配对散点图

所属页面：[M11e Decoder-Muon](../methods/M11e.md#figures) · [放大图](scatter_M11e.png)

PASS_OLD_GATE_FAIL_FULL144（Stage 3 全量 144 组判定 FAIL_GATE）

![M11e Decoder-Muon 配对散点图](scatter_M11e.png)

### Stage2_CondFlowRes 配对散点图

所属页面：[Stage2_CondFlowRes](../methods/Stage2-CondFlowRes.md#figures) · [放大图](scatter_Stage2_CondFlowRes.png)

PASS_DIST_6CTX（6/6 背景 var_r 与 cov Fro 全面优于 MeanCorr 与 LA+FMM，且均值指标零退步）

![Stage2_CondFlowRes 配对散点图](scatter_Stage2_CondFlowRes.png)

### LA＋FMM 配对散点图

所属页面：[LA＋FMM](../methods/LA-FMM.md#figures) · [放大图](scatter_LA_FMM.png)

BASELINE_OUTPERFORMED（6/6 背景严重欠离散，全面落后于 Stage2_CondFlowRes 与 MeanCorr）

![LA＋FMM 配对散点图](scatter_LA_FMM.png)

### Linear-Ridge / DirectSub / Ctrl-Only 配对散点图

所属页面：[Linear-Ridge / DirectSub / Ctrl-Only](../methods/Linear-Ridge.md#figures) · [放大图](scatter_Linear_Ridge.png)

EXTERNAL_BASELINE（证实 LA 主干在 6/6 背景全基因方向显著超越线性基线，同时披露 24h/72h RMSE 局部边界）

![Linear-Ridge / DirectSub / Ctrl-Only 配对散点图](scatter_Linear_Ridge.png)

### TrackA 无污染软否决 / 硬先验 配对散点图

所属页面：[TrackA 无污染软否决 / 硬先验](../methods/TrackA-SoftVeto.md#figures) · [放大图](scatter_TrackA_SoftVeto.png)

SPLIT_DUAL_BENCHMARK（静态先验双库反向；软否决可止损但无法双库双正）

![TrackA 无污染软否决 / 硬先验 配对散点图](scatter_TrackA_SoftVeto.png)

### 09 中心化 Sinkhorn 配对散点图

所属页面：[09 中心化 Sinkhorn](../methods/09.md#figures) · [放大图](scatter_09.png)

COMPLETED_NO_DUAL_GAIN（工程验收通过，但 GSE90063 四项全退且未缓解方差坍缩）

![09 中心化 Sinkhorn 配对散点图](scatter_09.png)

### 10 纯 Monge Gap* 配对散点图

所属页面：[10 纯 Monge Gap*](../methods/10.md#figures) · [放大图](scatter_10.png)

GATE_FAILED_MARGINAL_ERROR（固定 16 步 144/144 组边缘误差超限，双库 Cosine/RMSE 退步）

![10 纯 Monge Gap* 配对散点图](scatter_10.png)

## 四、v12 Batch 1–7 初筛候选配对散点图（24 张，仅初筛门控）

### M01（M01_CIPHER_FDT）门控配对散点图

所属页面：[M01](../methods/M01.md#figures) · [放大图](scatter_M01.png)

FAIL（仅初筛门控淘汰：GSE90063 微跌 -0.000726，GSE211862 零增益）

![M01（M01_CIPHER_FDT）门控配对散点图](scatter_M01.png)

### M02（M02_GenePT_STRING_LOO_Alpha）门控配对散点图

所属页面：[M02](../methods/M02.md#figures) · [放大图](scatter_M02.png)

FAIL（仅初筛门控淘汰：GSE90063 零增益，GSE211862 退步 -0.007975）

![M02（M02_GenePT_STRING_LOO_Alpha）门控配对散点图](scatter_M02.png)

### M03（M03_Zo1_KernelHead）门控配对散点图

所属页面：[M03](../methods/M03.md#figures) · [放大图](scatter_M03.png)

FAIL（仅初筛门控淘汰：几乎零增益或微跌）

![M03（M03_Zo1_KernelHead）门控配对散点图](scatter_M03.png)

### M04（M04_Meta_6to1_Episodic）门控配对散点图

所属页面：[M04](../methods/M04.md#figures) · [放大图](scatter_M04.png)

FAIL（Batch 2 v2 初筛淘汰：双库均负于 Base_Fresh）

![M04（M04_Meta_6to1_Episodic）门控配对散点图](scatter_M04.png)

### M05（M05_PB_LogFC_Align）门控配对散点图

所属页面：[M05](../methods/M05.md#figures) · [放大图](scatter_M05.png)

FAIL（Batch 2 v2 初筛淘汰：双库显著退步）

![M05（M05_PB_LogFC_Align）门控配对散点图](scatter_M05.png)

### M06（M06_GLS_CondBalance）门控配对散点图

所属页面：[M06](../methods/M06.md#figures) · [放大图](scatter_M06.png)

FAIL（Batch 2 v2 初筛淘汰：GSE90063 退步 -0.0201，GSE211862 退步 -0.0094）

![M06（M06_GLS_CondBalance）门控配对散点图](scatter_M06.png)

### M07（M07_Algebraic_Closure）门控配对散点图

所属页面：[M07](../methods/M07.md#figures) · [放大图](scatter_M07.png)

FAIL（Batch 2 v2 严重退化淘汰：-0.1929 / -0.2420）

![M07（M07_Algebraic_Closure）门控配对散点图](scatter_M07.png)

### M08（M08_DRIFT_SplitCell）门控配对散点图

所属页面：[M08](../methods/M08.md#figures) · [放大图](scatter_M08.png)

FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0139）

![M08（M08_DRIFT_SplitCell）门控配对散点图](scatter_M08.png)

### M09（M09_ZeroAnchor_DeltaDec）门控配对散点图

所属页面：[M09](../methods/M09.md#figures) · [放大图](scatter_M09.png)

FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0147）

![M09（M09_ZeroAnchor_DeltaDec）门控配对散点图](scatter_M09.png)

### M10（M10_Sinkhorn_OT_Pairing）门控配对散点图

所属页面：[M10](../methods/M10.md#figures) · [放大图](scatter_M10.png)

FAIL（Batch 3 初筛淘汰：双库均负，GSE211862 退步 -0.0447）

![M10（M10_Sinkhorn_OT_Pairing）门控配对散点图](scatter_M10.png)

### M11（M11_Muon_Spectral）门控配对散点图

所属页面：[M11](../methods/M11.md#figures) · [放大图](scatter_M11.png)

ADVANCE_TO_B4（Batch 3 初筛通过并进入 Batch 4 官方对齐拆分；后续全量线 M11e 证伪）

![M11（M11_Muon_Spectral）门控配对散点图](scatter_M11.png)

### M12（M12_ASAM_SWA）门控配对散点图

所属页面：[M12](../methods/M12.md#figures) · [放大图](scatter_M12.png)

FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0155）

![M12（M12_ASAM_SWA）门控配对散点图](scatter_M12.png)

### M11a（M11a_Muon_DecEncOnly）门控配对散点图

所属页面：[M11a](../methods/M11a.md#figures) · [放大图](scatter_M11a.png)

FAIL（Batch 4 v2 淘汰：GSE90063 胜率仅 1/4）

![M11a（M11a_Muon_DecEncOnly）门控配对散点图](scatter_M11a.png)

### M11c（M11c_Muon_SWA）门控配对散点图

所属页面：[M11c](../methods/M11c.md#figures) · [放大图](scatter_M11c.png)

PASS_OLD_GATE（仅旧 4 折过线；因同线 M11e 全量证伪与重训基线偏移，未送全量）

![M11c（M11c_Muon_SWA）门控配对散点图](scatter_M11c.png)

### N01（N01_GEARS_GraphProp）门控配对散点图

所属页面：[N01](../methods/N01.md#figures) · [放大图](scatter_N01.png)

FAIL（Batch 5 v2 硬门控淘汰：GSE211862 暴跌 -0.0805）

![N01（N01_GEARS_GraphProp）门控配对散点图](scatter_N01.png)

### N02（N02_PertMix_Hypercube）门控配对散点图

所属页面：[N02](../methods/N02.md#figures) · [放大图](scatter_N02.png)

FAIL（Batch 5 v2 硬门控淘汰：双库均负，GSE211862 -0.0357）

![N02（N02_PertMix_Hypercube）门控配对散点图](scatter_N02.png)

### N03（N03_CosineLR_EMA）门控配对散点图

所属页面：[N03](../methods/N03.md#figures) · [放大图](scatter_N03.png)

FAIL（Batch 5 v2 硬门控淘汰：轮级 0.995 EMA 滞后与早停欠拟合导致双库暴跌）

![N03（N03_CosineLR_EMA）门控配对散点图](scatter_N03.png)

### N04（N04_SafeDecMuon_EMA）门控配对散点图

所属页面：[N04](../methods/N04.md#figures) · [放大图](scatter_N04.png)

FAIL（Batch 5 v2 严重发散淘汰：-0.3592 / -0.6718，彻底终止 Muon 线）

![N04（N04_SafeDecMuon_EMA）门控配对散点图](scatter_N04.png)

### N05（N05_ZeroOrigin_PertCenter）门控配对散点图

所属页面：[N05](../methods/N05.md#figures) · [放大图](scatter_N05.png)

FAIL（Batch 6 硬门控淘汰：GSE90063 负值且双库 RMSE 恶化）

![N05（N05_ZeroOrigin_PertCenter）门控配对散点图](scatter_N05.png)

### N07（N07_CleanPert_AdamW）门控配对散点图

所属页面：[N07](../methods/N07.md#figures) · [放大图](scatter_N07.png)

FAIL（Batch 6 硬门控淘汰：双库均负，GSE211862 -0.0396）

![N07（N07_CleanPert_AdamW）门控配对散点图](scatter_N07.png)

### N08（N08_PseudoHuber_Recon）门控配对散点图

所属页面：[N08](../methods/N08.md#figures) · [放大图](scatter_N08.png)

FAIL（Batch 6 硬门控淘汰：双库大幅退步 -0.0523 / -0.0843）

![N08（N08_PseudoHuber_Recon）门控配对散点图](scatter_N08.png)

### N10（N10_ScheduleFree_Adam）门控配对散点图

所属页面：[N10](../methods/N10.md#figures) · [放大图](scatter_N10.png)

INCIDENT_ZERO_GRAD_BUG（实现事故：opt=None 分支漏调 zero_grad，结果不作为方法学术否定）

![N10（N10_ScheduleFree_Adam）门控配对散点图](scatter_N10.png)

### N11（N11_StepEMA_MultiCtrl_K4）门控配对散点图

所属页面：[N11](../methods/N11.md#figures) · [放大图](scatter_N11.png)

FAIL（Batch 7 硬门控淘汰：双库均弱于 N06 且 RMSE 升高）

![N11（N11_StepEMA_MultiCtrl_K4）门控配对散点图](scatter_N11.png)

### N12（N12_StepEMA_InputGeneDrop）门控配对散点图

所属页面：[N12](../methods/N12.md#figures) · [放大图](scatter_N12.png)

FAIL（Batch 7 硬门控淘汰：GSE211862 显著弱于 N06，远逊于同批 N09）

![N12（N12_StepEMA_InputGeneDrop）门控配对散点图](scatter_N12.png)

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [散点图索引](../plots/README.md) · [损失曲线索引](../byloss/plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

## 历史结果图（保留）

以下 11 张 `method_*.png` 保留自上一版发布，便于复查历史结果。当前方法详情页同时提供新的配对散点图。

![Legacy method 09](method_09_results.png)
![Legacy method 10](method_10_results.png)
![Legacy Base](method_Base.png)
![Legacy LA-FMM](method_LA_FMM.png)
![Legacy Linear Ridge](method_Linear_Ridge.png)
![Legacy M11e](method_M11e.png)
![Legacy N06](method_N06.png)
![Legacy N09 main24](method_N09_main24.png)
![Legacy N09a](method_N09a.png)
![Legacy Stage2 CondFlowRes](method_Stage2_CondFlowRes.png)
![Legacy TrackA SoftVeto](method_TrackA_SoftVeto.png)

- [HardPrior-Trainable paired scatter](scatter_HardPrior_Trainable_Reconstruction.png)

![HardPrior-Trainable paired scatter](scatter_HardPrior_Trainable_Reconstruction.png)


## v13 plots

- `v13_real_loss_curve.png`
- `v13_step2_affineln_geometry.png`
- `v13_step3_geola_flow.png`
- `v13_step4_external_baselines.png`
- `v13_step5_norman19.png`
- `v13_step6_external_baselines.png`

![v13 real loss](v13_real_loss_curve.png)
![v13 Step2 geometry](v13_step2_affineln_geometry.png)
![v13 GeoLA-Flow](v13_step3_geola_flow.png)
![v13 Step4 baselines](v13_step4_external_baselines.png)
![v13 Norman19](v13_step5_norman19.png)
![v13 Step6 baselines](v13_step6_external_baselines.png)

![v13_step3_geola_flow_scatter.png](v13_step3_geola_flow_scatter.png)
![v13_step4_decoder_scatter.png](v13_step4_decoder_scatter.png)
![v13_step5_norman19_scatter.png](v13_step5_norman19_scatter.png)
![v13_step6_decoder_scatter.png](v13_step6_decoder_scatter.png)
![v13_step2_affineln_scatter.png](v13_step2_affineln_scatter.png)

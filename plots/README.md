# 全部结果图索引（共 18 张高清 PNG）

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

本页汇总 `latent-additive-multicontext-benchmark` 仓库的全部 **16 张高清结果图**（5 张总览/专题诊断图 + 11 张方法页专属结果图）。首页表格保持清爽，所有结果图均已内嵌至各自对应的超链接页面（`methods/*.md`、`diagnostics/*.md`、`contexts6.md`、`screening.md`），并可在本页集中检索与查阅。全部 PNG 均剥离元数据并通过 `PIL.Image.verify()` 核验。

## 一、快速索引表

| 序号 | 结果图标题 | 所属方法 / 专题页 | 直接查看 | 核心要点 |
|---:|---|---|---|---|
| 1 | 2×2 因子消融与潜空间几何修复 | [漏洞一诊断](../diagnostics/pert-encoder-layernorm.md#figures) · [N09 方法页](../methods/N09.md#figures) | [原图 PNG](factorial_2x2_n09.png) | 主 24 向 576 组 NoLN × StepEMA 超加性协同与 3:1 范数比/可加误差修复。 |
| 2 | 六背景 84 方向 N09 vs Base 泛化实测 | [六背景全景](../contexts6.md#figures) · [N09 方法页](../methods/N09.md#figures) | [原图 PNG](contexts6_n09_vs_base.png) | N09 在 68/84 方向提升 Cosine、6/6 背景降低 RMSE，同时披露 BMDC 3h 反例。 |
| 3 | 六背景单细胞分布保真对比 | [漏洞三诊断](../diagnostics/within-batch-variance.md#figures) · [Stage2_CondFlowRes](../methods/Stage2-CondFlowRes.md#figures) | [原图 PNG](contexts6_condflow_dist.png) | Stage2_CondFlowRes vs MeanCorr vs LA+FMM vs Base 四项单细胞分布指标对比。 |
| 4 | 方向 C 零训练失败预警（84 方向） | [漏洞二诊断](../diagnostics/target-specificity.md#figures) · [六背景全景](../contexts6.md#trackc) | [原图 PNG](track_c_warning_84dirs.png) | D_sub / D_tri 跨 6 背景稳健预警失败方向，背景内分析严格证伪 R_BC 辛普森悖论。 |
| 5 | v12 Cosine 初筛漏斗 27 项全记录 | [初筛漏斗页](../screening.md#figures) | [原图 PNG](screening_funnel_v12.png) | 旧 4 折×2 种子门控假阳性（M11e）与 8 折×3 种子硬门控全量过线（N09）对比。 |
| 6 | Track A 静态先验软否决与事故对照 | [TrackA-SoftVeto](../methods/TrackA-SoftVeto.md#figures) | [原图 PNG](method_TrackA_SoftVeto.png) | GSE90063 vs GSE211862 双库相反、软否决止损及 Clean vs Legacy Full432 事故对照。 |
| 7 | N09 主两库 24 方向逐靶表现 | [N09 NoLN＋StepEMA](../methods/N09.md#figures) | [原图 PNG](method_N09_main24.png) | GSE90063 11/12 胜与 GSE211862 8/12 胜，标注 P1/P2 Pou5f1 反例与双库 ΔRMSE 下降。 |
| 8 | N09a 仅去扰动 LN 逐靶与几何变化 | [N09a 仅去扰动 LN](../methods/N09a.md#figures) | [原图 PNG](method_N09a.png) | 单去 LN 驱动 RMSE 大降与范数/可加性修复，但无 EMA 时 Pou5f1 震荡拉低 GSE211862 均值。 |
| 9 | N06 仅 StepEMA 逐靶表现 | [N06 StepEMA](../methods/N06.md#figures) | [原图 PNG](method_N06.png) | GSE211862 过表达库显著正收益 (+0.0085) vs GSE90063 P2–P4 敲除子集拖累 (-0.0013)。 |
| 10 | M11e Decoder-Muon 全量 144 组反例 | [M11e Decoder-Muon](../methods/M11e.md#figures) | [原图 PNG](method_M11e.png) | 旧 4 折假阳性 vs 全量 24 折双库退步，高亮 P2 Pou5f1 -0.1001 崩塌反例。 |
| 11 | 原版 LA 六背景基线与方差坍缩画像 | [原版 LA Base](../methods/Base.md#figures) | [原图 PNG](method_Base.png) | 6 背景 Cosine / RMSE / MMD PCA 基线分布与批内方差比 ~1e-8~1e-7 坍缩诊断。 |
| 12 | Stage2_CondFlowRes 六背景高阶分布净收益 | [Stage2_CondFlowRes](../methods/Stage2-CondFlowRes.md#figures) | [原图 PNG](method_Stage2_CondFlowRes.png) | 6/6 背景 var_r 与 cov Fro 胜 MeanCorr、5/6 背景 W1 更低且均值零退步。 |
| 13 | LA+FMM 六背景欠离散对比 | [LA＋FMM](../methods/LA-FMM.md#figures) | [原图 PNG](method_LA_FMM.png) | 6 背景方差比坍缩在 0.14–0.39、LogVar MAE 高出 3.5–22 倍与 MMD 落后。 |
| 14 | 外部透明基线 Linear-Ridge & Ctrl-Only | [Linear-Ridge](../methods/Linear-Ridge.md#figures) | [原图 PNG](method_Linear_Ridge.png) | 6 背景 Cosine（Base 全胜）vs RMSE / same_r（如实披露线性基线局部优势）。 |
| 15 | 09 中心化 Sinkhorn 逐靶表现与真实损失曲线 | [09 中心化 Sinkhorn](../methods/09.md#figures) | [原图 PNG](method_09_results.png) | 24 方向 ΔCosine/ΔRMSE 与代表折真实训练/验证总损失曲线（平稳收敛但未破方差坍缩）。 |
| 16 | 10 纯 Monge Gap 逐靶表现与验证损失剧烈回升 | [10 纯 Monge Gap](../methods/10.md#figures) | [原图 PNG](method_10_results.png) | 24 方向退步、真实训练/验证曲线剧烈回升与固定 16 步 144/144 组边缘误差超限标注。 |

## 二、总览与专题诊断图（5 张）

### 2×2 因子消融与潜空间几何修复

所属页面：[漏洞一诊断](../diagnostics/pert-encoder-layernorm.md#figures) · [N09 方法页](../methods/N09.md#figures) · [放大图](factorial_2x2_n09.png)

主 24 向 576 组 NoLN × StepEMA 超加性协同与 3:1 范数比/可加误差修复。

![2×2 因子消融与潜空间几何修复](factorial_2x2_n09.png)
### 六背景 84 方向 N09 vs Base 泛化实测

所属页面：[六背景全景](../contexts6.md#figures) · [N09 方法页](../methods/N09.md#figures) · [放大图](contexts6_n09_vs_base.png)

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

## 三、全部 11 篇方法页专属结果图（11 张）

### Track A 静态先验软否决与事故对照

所属页面：[TrackA-SoftVeto](../methods/TrackA-SoftVeto.md#figures) · [放大图](method_TrackA_SoftVeto.png)

GSE90063 vs GSE211862 双库相反、软否决止损及 Clean vs Legacy Full432 事故对照。

![Track A 静态先验软否决与事故对照](method_TrackA_SoftVeto.png)
### N09 主两库 24 方向逐靶表现

所属页面：[N09 NoLN＋StepEMA](../methods/N09.md#figures) · [放大图](method_N09_main24.png)

GSE90063 11/12 胜与 GSE211862 8/12 胜，标注 P1/P2 Pou5f1 反例与双库 ΔRMSE 下降。

![N09 主两库 24 方向逐靶表现](method_N09_main24.png)
### N09a 仅去扰动 LN 逐靶与几何变化

所属页面：[N09a 仅去扰动 LN](../methods/N09a.md#figures) · [放大图](method_N09a.png)

单去 LN 驱动 RMSE 大降与范数/可加性修复，但无 EMA 时 Pou5f1 震荡拉低 GSE211862 均值。

![N09a 仅去扰动 LN 逐靶与几何变化](method_N09a.png)
### N06 仅 StepEMA 逐靶表现

所属页面：[N06 StepEMA](../methods/N06.md#figures) · [放大图](method_N06.png)

GSE211862 过表达库显著正收益 (+0.0085) vs GSE90063 P2–P4 敲除子集拖累 (-0.0013)。

![N06 仅 StepEMA 逐靶表现](method_N06.png)
### M11e Decoder-Muon 全量 144 组反例

所属页面：[M11e Decoder-Muon](../methods/M11e.md#figures) · [放大图](method_M11e.png)

旧 4 折假阳性 vs 全量 24 折双库退步，高亮 P2 Pou5f1 -0.1001 崩塌反例。

![M11e Decoder-Muon 全量 144 组反例](method_M11e.png)
### 原版 LA 六背景基线与方差坍缩画像

所属页面：[原版 LA Base](../methods/Base.md#figures) · [放大图](method_Base.png)

6 背景 Cosine / RMSE / MMD PCA 基线分布与批内方差比 ~1e-8~1e-7 坍缩诊断。

![原版 LA 六背景基线与方差坍缩画像](method_Base.png)
### Stage2_CondFlowRes 六背景高阶分布净收益

所属页面：[Stage2_CondFlowRes](../methods/Stage2-CondFlowRes.md#figures) · [放大图](method_Stage2_CondFlowRes.png)

6/6 背景 var_r 与 cov Fro 胜 MeanCorr、5/6 背景 W1 更低且均值零退步。

![Stage2_CondFlowRes 六背景高阶分布净收益](method_Stage2_CondFlowRes.png)
### LA+FMM 六背景欠离散对比

所属页面：[LA＋FMM](../methods/LA-FMM.md#figures) · [放大图](method_LA_FMM.png)

6 背景方差比坍缩在 0.14–0.39、LogVar MAE 高出 3.5–22 倍与 MMD 落后。

![LA+FMM 六背景欠离散对比](method_LA_FMM.png)
### 外部透明基线 Linear-Ridge & Ctrl-Only

所属页面：[Linear-Ridge](../methods/Linear-Ridge.md#figures) · [放大图](method_Linear_Ridge.png)

6 背景 Cosine（Base 全胜）vs RMSE / same_r（如实披露线性基线局部优势）。

![外部透明基线 Linear-Ridge & Ctrl-Only](method_Linear_Ridge.png)
### 09 中心化 Sinkhorn 逐靶表现与真实损失曲线

所属页面：[09 中心化 Sinkhorn](../methods/09.md#figures) · [放大图](method_09_results.png)

24 方向 ΔCosine/ΔRMSE 与代表折真实训练/验证总损失曲线（平稳收敛但未破方差坍缩）。

![09 中心化 Sinkhorn 逐靶表现与真实损失曲线](method_09_results.png)
### 10 纯 Monge Gap 逐靶表现与验证损失剧烈回升

所属页面：[10 纯 Monge Gap](../methods/10.md#figures) · [放大图](method_10_results.png)

24 方向退步、真实训练/验证曲线剧烈回升与固定 16 步 144/144 组边缘误差超限标注。

![10 纯 Monge Gap 逐靶表现与验证损失剧烈回升](method_10_results.png)

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)


### Track A evidence audits

The Track A page links two audit figures generated by `build_track_a_figures.py`. They document missing evidence without fabricating a loss history or sample-level predictions.

- [Training / validation loss audit](track_a_training_validation_loss_audit.png)

![Track A training and validation loss audit](track_a_training_validation_loss_audit.png)

- [Prediction-vs-target scatter audit](track_a_prediction_target_scatter_audit.png)

![Track A prediction-vs-target scatter audit](track_a_prediction_target_scatter_audit.png)

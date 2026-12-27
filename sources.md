# 方法索引、改动位置与文献/设计出处

[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [结果图索引](plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

下表收录本仓库全部正式验收方法、外部基线与全量反例。所有主干改动均保留 LatentAdditive 原版双编码器、潜向量逐维相加与原解码器结构；后处理与外部基线单独标注，不混作主干加模块证据。

| 方法 / 对照 | 类别 | 改动位置 | 原理概要与设计/文献出处 | 预测期生效 | 针对漏洞 |
|---|---|---|---|---|---|
| [原版 LA（Base_Sealed）](methods/Base.md) | 原版基线 | ①–⑤ | PerturBench 官方 LatentAdditive 基线（两层无仿射 LayerNorm 位于 `pert_encoder` 内）。 | 原主干 | 基线对照 |
| [N09 NoLN＋StepEMA](methods/N09.md) | v12 主干突破 | ②＋⑥ | 将 `pert_encoder` 内两层无仿射 `LayerNorm` 替换为 `Identity`（0 新增参数，推理直接生效），叠加步级参数指数平均 StepEMA（decay `min(0.995, (1+t)/(10+t))`）。本项目机制诊断与 2×2 因子消融核心发现。 | **是（NoLN）** | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md) |
| [N09a 仅去扰动 LN](methods/N09a.md) | v12 消融臂 | ② 扰动编码 | 仅移除 `pert_encoder` 两层无仿射 `LayerNorm`，保留原始 Adam 优化器与早停规则，隔离结构改动的独立效应。 | **是** | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md) |
| [N06 StepEMA](methods/N06.md) | v12 消融臂 | ⑥ 参数平均 | 保持原版网络结构不变，仅在 `fit.py` 同口径训练中维护步级 EMA 权重并用于验证选轮与推理。 | 仅影响权重 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md)（优化稳定） |
| [M11e Decoder-Muon](methods/M11e.md) | v12 全量反例 | ⑥ 优化器 | 仅对解码器线性层应用 Muon 正交更新（Newton-Schulz 迭代）。旧 4 折初筛通过，Stage 3 全量 144 组双库均退步（FAIL_GATE）。 | 仅影响权重 | 全量反例 |
| [Stage2_CondFlowRes](methods/Stage2-CondFlowRes.md) | v8 条件残差流 | ⑤ 条件残差流 | 冻结原版 LA 条件均值预测，在训练可见残差的冻结 PCA 坐标上学习条件残差流（CondFlow），叠加非负与精确均值回调以恢复协方差与单细胞边际分布。 | **是（残差模块）** | [方差坍缩](diagnostics/within-batch-variance.md) |
| [Base＋MeanCorr](methods/Stage2-CondFlowRes.md#meancorr) | 零训练对照 | ⑤ 后处理 | 零训练直接复用同批训练对照细胞的中心化残差，执行非负截断与逐基因均值回调。 | **是（后处理）** | [方差坍缩](diagnostics/within-batch-variance.md) |
| [LA＋FMM（Raw / NonNeg_MeanCorr）](methods/LA-FMM.md) | 外部方法复现 | ⑤ 分布校正 | 参考单变量边际流匹配（Flow Matching Marginals）思路，在冻结均值上拟合逐条件中心化残差的一维边际传输；提供原始版与非负校均版。 | **是（后处理）** | [方差坍缩](diagnostics/within-batch-variance.md) |
| [Linear-Ridge / DirectSub / Ctrl-Only](methods/Linear-Ridge.md) | 外部透明基线 | 独立基线 | 仅用训练可见条件拟合基因空间线性岭回归（或直接减法），以及零信号 `Ctrl-Only` 基线，用于检验神经网络主干相对透明线性模型的净收益。 | 独立模型 | [减法失效](diagnostics/target-specificity.md)（外部参照） |
| [TrackA 无污染软否决 / 硬先验](methods/TrackA-SoftVeto.md) | v7 先验探索 | ② 潜空间锚定 | 复用冻结 Base 权重，基于静态 STRING v12 蛋白互作图或对照共表达网络构造潜空间先验锚定，并用可见条件一致性执行软否决；同时公开早期 `alpha=0` 训练失配事故对照。 | **是（锚定插值）** | [减法失效](diagnostics/target-specificity.md) |
| [09 中心化 Sinkhorn](methods/09.md) | Phase 1 收官 4A | ⑥ OT 损失 | 在批内中心化表达上计算去偏 Sinkhorn 散度损失，试图缓解批内方差坍缩同时不破坏均值。 | 仅训练损失 | [方差坍缩](diagnostics/within-batch-variance.md) |
| [10 纯 Monge Gap](methods/10.md) | Phase 1 收官 4B | ⑥ OT 损失 | 引入 Monge Gap 传输正则项；固定 16 步迭代求解在 144/144 组均超出 0.001 边缘误差容差（门控未通过），原样留档披露。 | 仅训练损失 | [方差坍缩](diagnostics/within-batch-variance.md)（门控未过） |

[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [结果图索引](plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

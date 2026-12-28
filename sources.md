# 全部 35 项方法总索引、改动位置与文献出处



[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [散点图索引](plots/README.md) · [损失曲线索引](byloss/plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

本页收录本仓库全部 **11 篇正式验收/外部基线方法详情页**（含 5 项锚点对照）与 **27 项 v12 Batch 1–7 初筛漏斗候选**（其中 `M11e`、`N06`、`N09` 兼具门控与全量 144 组记录，其余 24 项各具独立初筛详情页，合计 **36 篇 `methods/*.md`**）。所有主干改动均保留 LatentAdditive 原版双编码器、潜向量逐维相加与原解码器结构；后处理、静态先验与外部基线均单独标注。

## 一、正式全量验收、2×2 消融、分布保真与外部基线（11 篇主方法页 + 5 项锚点对照）

| 方法 / 对照（点击查看详情页） | 类别 | 改动位置 | 新增参数 | 预测期生效 | 对应漏洞 | 散点图 / 损失曲线 |
|---|---|---|---|---|---|---|
| [原版 LA（Base_Sealed）](methods/Base.md) | 原版基线 | ①–⑤ 完整原版主干 | 0（原版主干基线） | 原版主干前向推理 | [漏洞一 · 扰动 LN 缩放](diagnostics/pert-encoder-layernorm.md) · [漏洞二 · 减法失效](diagnostics/target-specificity.md) · [漏洞三 · 方差坍缩](diagnostics/within-batch-variance.md) | [散点图](methods/Base.md#figures) · [双库 144 组损失曲线](methods/Base.md#curves) |
| [N09 NoLN＋StepEMA](methods/N09.md) | v12 主干突破（全量 + 6 背景泛化） | ② 扰动编码（去 LN）＋ ⑥ 步级参数平均（StepEMA） | 0（替换两层无仿射 LayerNorm 为 Identity，0 新增权重参数） | 是（NoLN 在推理期主干前向路径内直接生效；StepEMA 决定最终收敛权重） | [新机制 / 漏洞一 · 扰动编码器 LayerNorm 破坏剂量缩放](diagnostics/pert-encoder-layernorm.md) | [散点图](methods/N09.md#figures) · [双库 144 组损失曲线](methods/N09.md#curves) |
| [N09a 仅去扰动 LN](methods/N09a.md) | v12 2×2 消融臂（全量 144 组） | ② 扰动编码（仅去 LN，无 StepEMA） | 0（替换两层无仿射 LayerNorm 为 Identity） | 是（NoLN 在推理期主干前向路径内直接生效） | [新机制 / 漏洞一 · 扰动编码器 LayerNorm 破坏剂量缩放](diagnostics/pert-encoder-layernorm.md) | [散点图](methods/N09a.md#figures) · [双库 144 组损失曲线](methods/N09a.md#curves) |
| [N06 StepEMA](methods/N06.md) | v12 2×2 消融臂（硬门控 + 全量 144 组） | ⑥ 参数平均（StepEMA，保留原版 LN） | 0（推理期参数量与结构与原版完全一致；训练期维护 1 份 EMA 影子副本） | 仅通过训练期平滑后的最终权重生效（无新增推理模块或前向改动） | [新机制 / 漏洞一 · 扰动编码器 LayerNorm 破坏剂量缩放](diagnostics/pert-encoder-layernorm.md)（优化稳定对照） | [散点图](methods/N06.md#figures) · [双库 144 组损失曲线](methods/N06.md#curves) |
| [M11e Decoder-Muon](methods/M11e.md) | v12 全量证伪反例（Stage 3 FAIL_GATE） | ⑥ 优化器（仅解码器 2D 权重用 Muon） | 0（仅优化器状态变更；无新增模型参数） | 仅影响训练后权重（无推理期新增模块） | [新机制 / 漏洞一 · 扰动 LN 缩放](diagnostics/pert-encoder-layernorm.md)（旧门控假阳性全量证伪反例） | [散点图](methods/M11e.md#figures) · [双库 144 组损失曲线](methods/M11e.md#curves) |
| [Stage2_CondFlowRes](methods/Stage2-CondFlowRes.md) | v8 条件残差流（全量 + 6 背景分布保真） | ⑤ 输出侧条件残差流（冻结原主干均值） | 16,544（冻结主干外独立条件残差流 MLP，PCA=32 维）；`Base＋MeanCorr` 为 0 新增参数 | 是（推理期生成扰动条件单细胞残差并叠加至冻结主干均值） | [漏洞三 · 批内方差坍缩与条件残差流](diagnostics/within-batch-variance.md) | [散点图](methods/Stage2-CondFlowRes.md#figures) · [双库 144 组损失曲线](methods/Stage2-CondFlowRes.md#curves) |
| [LA＋FMM](methods/LA-FMM.md) | v8 外部分布方法对照（6 背景） | ⑤ 分布后处理（单变量边际流匹配） | 0 主干新增参数（逐基因非参数/分位边际映射后处理） | 是（作为输出侧后处理对照） | [漏洞三 · 批内方差坍缩与条件残差流](diagnostics/within-batch-variance.md) | [散点图](methods/LA-FMM.md#figures) · [零训练诊断图](methods/LA-FMM.md#curves) |
| [Linear-Ridge / DirectSub / Ctrl-Only](methods/Linear-Ridge.md) | v8 外部透明基线（6 背景） | 独立外部线性基线（非 LA 主干） | 独立线性模型（基因空间 `3 × 2,000 = 6,000` 闭式岭回归系数；不修改 LA 主干） | 独立模型直接推理 | [漏洞二 · 减法失效与零训练失败预警](diagnostics/target-specificity.md) | [散点图](methods/Linear-Ridge.md#figures) · [零训练诊断图](methods/Linear-Ridge.md#curves) |
| [TrackA 无污染软否决 / 硬先验](methods/TrackA-SoftVeto.md) | v7 外部静态先验探索（双库 144 组 + 事故对照） | ② 潜空间锚定插值（冻结 Base，无重训） | 0（Clean 正式版基于冻结 Base 无新增可训练参数） | 是（推理期潜空间锚定插值） | [漏洞二 · 减法失效与零训练失败预警](diagnostics/target-specificity.md) | [散点图](methods/TrackA-SoftVeto.md#figures) · [零训练诊断图](methods/TrackA-SoftVeto.md#curves) |
| [HardPrior-Trainable-Reconstruction](methods/HardPrior-Trainable-Reconstruction.md) | v13 可训练先验受控实验（8折×3种子，双库同折 CPU 评测） | ② 潜空间硬先验正则（训练可见条件） | 0 新模块，更新原版 Base 全参数 | 是（训练后参数与推理期先验插值） | [漏洞二 · 减法失效](diagnostics/target-specificity.md) | [散点图](methods/HardPrior-Trainable-Reconstruction.md#figures) · [训练/验证损失](methods/HardPrior-Trainable-Reconstruction.md#curves) |
| [09 中心化 Sinkhorn](methods/09.md) | Phase 1 收官 4A（全量 144 组） | ⑥ 训练损失（批内中心化去偏 Sinkhorn 散度） | 0（仅训练损失改动，推理期零新增参数） | 否（仅训练损失生效，推理期网络结构同原版 Base） | [漏洞三 · 批内方差坍缩与条件残差流](diagnostics/within-batch-variance.md) | [散点图](methods/09.md#figures) · [双库 144 组损失曲线](methods/09.md#curves) |
| [10 纯 Monge Gap*](methods/10.md) | Phase 1 收官 4B（全量 144 组 · 门控未通过） | ⑥ 训练损失（Monge Gap 传输正则） | 0（仅训练损失改动，推理期零新增参数） | 否（仅训练损失生效） | [漏洞三 · 批内方差坍缩与条件残差流](diagnostics/within-batch-variance.md) | [散点图](methods/10.md#figures) · [双库 144 组损失曲线](methods/10.md#curves) |
| [Base＋MeanCorr](methods/Stage2-CondFlowRes.md#meancorr) | 零训练分布对照 | ⑤ 对照残差复用＋校均 | 0 | 是（后处理） | [漏洞三 · 方差坍缩](diagnostics/within-batch-variance.md) | 见宿主详情页 |
| [LA＋FMM（Raw / NonNeg）](methods/LA-FMM.md#fmm-raw) | 外部单变量流对照 | ⑤ 逐基因边际流匹配 | 0 | 是（后处理） | [漏洞三 · 方差坍缩](diagnostics/within-batch-variance.md) | 见宿主详情页 |
| [Linear-DirectSub](methods/Linear-Ridge.md#direct-sub) | 外部透明基线 | 独立直接减法基线 | 0（闭式） | 独立模型 | [漏洞二 · 减法失效](diagnostics/target-specificity.md) | 见宿主详情页 |
| [Ctrl-Only 对照](methods/Linear-Ridge.md#ctrl-only) | 外部零信号下界 | 独立零扰动对照 | 0 | 独立对照 | 零扰动下界 | 见宿主详情页 |
| [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md#hard-prior) | v7 静态先验对照 | ② 冻结 Base 硬先验锚定 | 0 | 是（锚定插值） | [漏洞二 · 减法失效](diagnostics/target-specificity.md) | 见宿主详情页 |

## 二、v12 Cosine 漏斗 Batch 1–7 全部 27 项初筛候选（100% 独立详情页可点击）

| 批次 | 方法（点击查看详情页） | 改动位置 | 新增参数 | 曲线类型 | 门控裁定 | 散点图 / 曲线入口 |
|---|---|---|---|---|---|---|
| Batch1_CPU | [`M01_CIPHER_FDT`](methods/M01.md) | ⑤ 输出侧对照协方差谱滤波（零重训） | 0（纯 CPU 后处理滤波，仅 2 个验证选定标量超参 `γ*, w*`） | 纯 CPU 零训练诊断图 | `FAIL` | [散点图](methods/M01.md#figures) · [曲线/诊断](methods/M01.md#curves) |
| Batch1_CPU | [`M02_GenePT_STRING_LOO_Alpha`](methods/M02.md) | ⑤ 输出侧 GenePT/STRING 留一先验插值（零重训） | 0（纯 CPU 后处理融合） | 纯 CPU 零训练诊断图 | `FAIL` | [散点图](methods/M02.md#figures) · [曲线/诊断](methods/M02.md#curves) |
| Batch1_CPU | [`M03_Zo1_KernelHead`](methods/M03.md) | ⑤ 输出侧低秩核岭残差修正头（零重训） | 0 主干参数（每折最多 6×2,000 低秩闭式核回归残差映射） | 纯 CPU 零训练诊断图 | `FAIL` | [散点图](methods/M03.md#figures) · [曲线/诊断](methods/M03.md#curves) |
| Batch2_GPU_v2 | [`M04_Meta_6to1_Episodic`](methods/M04.md) | ⑥ 训练策略（6→1 模拟单靶零测一阶元学习） | 0（无新增网络参数） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M04.md#figures) · [曲线/诊断](methods/M04.md#curves) |
| Batch2_GPU_v2 | [`M05_PB_LogFC_Align`](methods/M05.md) | ⑥ 训练损失（批内伪体 log2FC 余弦＋SmoothL1 对齐） | 0（仅训练损失改动） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M05.md#figures) · [曲线/诊断](methods/M05.md#curves) |
| Batch2_GPU_v2 | [`M06_GLS_CondBalance`](methods/M06.md) | ⑥ 训练损失（条件样本量反平方根重加权） | 0（仅样本加权损失） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M06.md#figures) · [曲线/诊断](methods/M06.md#curves) |
| Batch2_GPU_v2 | [`M07_Algebraic_Closure`](methods/M07.md) | ⑥ 训练损失（三条减法路径代数闭合一致性正则） | 0（仅训练正则项） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M07.md#figures) · [曲线/诊断](methods/M07.md#curves) |
| Batch3_GPU | [`M08_DRIFT_SplitCell`](methods/M08.md) | ③ 潜空间分区相加（前 16 维细胞不变＋后 16 维扰动相加） | 0（原版 32 维潜向量内部通道切分，无新增参数） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M08.md#figures) · [曲线/诊断](methods/M08.md#curves) |
| Batch3_GPU | [`M09_ZeroAnchor_DeltaDec`](methods/M09.md) | ④＋⑥ 零扰动锚定重构与稀疏差分正则 | 0（无新增网络参数） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M09.md#figures) · [曲线/诊断](methods/M09.md#curves) |
| Batch3_GPU | [`M10_Sinkhorn_OT_Pairing`](methods/M10.md) | ① 训练数据配对（Sinkhorn 最优传输对照-扰动细胞配对） | 0（仅训练数据配对采样策略改动） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M10.md#figures) · [曲线/诊断](methods/M10.md#curves) |
| Batch3_GPU | [`M11_Muon_Spectral`](methods/M11.md) | ⑥ 优化器（全部 2D 权重矩阵应用 Muon 正交更新） | 0（无新增模型参数；Muon 管理 623,232 个原版 2D 权重） | 真实 epoch 损失曲线 | `ADVANCE_TO_B4` | [散点图](methods/M11.md#figures) · [曲线/诊断](methods/M11.md#curves) |
| Batch3_GPU | [`M12_ASAM_SWA`](methods/M12.md) | ⑥ 优化器与权重平均（自适应锐度最小化 ASAM ＋ Top-5 SWA） | 0（无新增模型参数） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M12.md#figures) · [曲线/诊断](methods/M12.md#curves) |
| Batch4_v2_Clean | [`M11a_Muon_DecEncOnly`](methods/M11a.md) | ⑥ 优化器（基因编码器＋解码器 2D 参数用 Muon，扰动编码器用 Adam） | 0（无新增模型参数） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/M11a.md#figures) · [曲线/诊断](methods/M11a.md#curves) |
| Batch4_v2_Clean | [`M11c_Muon_SWA`](methods/M11c.md) | ⑥ 优化器与权重平均（GeneEnc+Dec Muon ＋ Top-5 SWA） | 0（无新增模型参数） | 真实 epoch 损失曲线 | `PASS_OLD_GATE` | [散点图](methods/M11c.md#figures) · [曲线/诊断](methods/M11c.md#curves) |
| Batch4_v2_Clean | [`M11e_Muon_DecOnly`](methods/M11e.md) | ⑥ 优化器（仅解码器 2D 权重用 Muon） | 0（仅优化器状态变更；无新增模型参数） | 真实 epoch 损失曲线 | `PASS_OLD_GATE_FAIL_FULL144` | [散点图](methods/M11e.md#figures) · [曲线/诊断](methods/M11e.md#curves) |
| Batch5_Hard8_v2 | [`N01_GEARS_GraphProp`](methods/N01.md) | ② 扰动编码（潜空间 GenePT+STRING 图传播残差分支） | 1,024（`gears_prop`: 32×32 零初始化可训练投影矩阵，外加 9 元固定邻接 buffer） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N01.md#figures) · [曲线/诊断](methods/N01.md#curves) |
| Batch5_Hard8_v2 | [`N02_PertMix_Hypercube`](methods/N02.md) | ①＋⑥ 批内扰动超立方体 Mixup 数据增强 | 0（纯训练期数据增强） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N02.md#figures) · [曲线/诊断](methods/N02.md#curves) |
| Batch5_Hard8_v2 | [`N03_CosineLR_EMA`](methods/N03.md) | ⑥ 学习率调度与轮级 EMA（CosineAnnealingLR ＋ Epoch-EMA） | 0（仅学习率调度与轮级 EMA） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N03.md#figures) · [曲线/诊断](methods/N03.md#curves) |
| Batch5_Hard8_v2 | [`N04_SafeDecMuon_EMA`](methods/N04.md) | ⑥ 优化器与轮级 EMA（保守 lr 解码器 Muon ＋ Epoch-EMA） | 0（无新增模型参数） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N04.md#figures) · [曲线/诊断](methods/N04.md#curves) |
| Batch6_Hard8 | [`N05_ZeroOrigin_PertCenter`](methods/N05.md) | ② 扰动编码输出零点中心化（`u - pert_enc(0)`） | 0（无新增参数，仅前向多一次常数向量 `pert_encoder(0)` 减法） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N05.md#figures) · [曲线/诊断](methods/N05.md#curves) |
| Batch6_Hard8 | [`N06_StepEMA_FitPy`](methods/N06.md) | ⑥ 参数平均（StepEMA，保留原版 LN） | 0（推理期参数量与结构与原版完全一致；训练期维护 1 份 EMA 影子副本） | 真实 epoch 损失曲线 | `PASS_GATE_TO_STAGE4` | [散点图](methods/N06.md#figures) · [曲线/诊断](methods/N06.md#curves) |
| Batch6_Hard8 | [`N07_CleanPert_AdamW`](methods/N07.md) | ②＋⑥ 关闭扰动编码器 Dropout ＋ AdamW 解耦权重衰减 | 0（无新增模型参数） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N07.md#figures) · [曲线/诊断](methods/N07.md#curves) |
| Batch6_Hard8 | [`N08_PseudoHuber_Recon`](methods/N08.md) | ⑥ 训练损失（鲁棒 Pseudo-Huber 重构损失） | 0（仅训练损失改动） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N08.md#figures) · [曲线/诊断](methods/N08.md#curves) |
| Batch7_StepEMA_Plus | [`N09_StepEMA_NoLN_PertEnc`](methods/N09.md) | ② 扰动编码（去 LN）＋ ⑥ 步级参数平均（StepEMA） | 0（替换两层无仿射 LayerNorm 为 Identity，0 新增权重参数） | 真实 epoch 损失曲线 | `PASS_GATE_AND_FULL_6CTX` | [散点图](methods/N09.md#figures) · [曲线/诊断](methods/N09.md#curves) |
| Batch7_StepEMA_Plus | [`N10_ScheduleFree_Adam`](methods/N10.md) | ⑥ 优化器（Schedule-Free Adam，本轮存在漏清梯度实现缺陷） | 0（无新增模型参数） | 真实 epoch 损失曲线 | `INCIDENT_ZERO_GRAD_BUG` | [散点图](methods/N10.md#figures) · [曲线/诊断](methods/N10.md#curves) |
| Batch7_StepEMA_Plus | [`N11_StepEMA_MultiCtrl_K4`](methods/N11.md) | ①＋⑥ 步级 EMA ＋ 单步 K=4 独立对照细胞配对平均损失 | 0（无新增模型参数；单步前向计算量增至 4×） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N11.md#figures) · [曲线/诊断](methods/N11.md#curves) |
| Batch7_StepEMA_Plus | [`N12_StepEMA_InputGeneDrop`](methods/N12.md) | ①＋⑥ 步级 EMA ＋ 输入对照表达 15% 基因随机失活 | 0（无新增模型参数） | 真实 epoch 损失曲线 | `FAIL` | [散点图](methods/N12.md#figures) · [曲线/诊断](methods/N12.md#curves) |

[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [散点图索引](plots/README.md) · [损失曲线索引](byloss/plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

## v13 专题页方法出处（2026-12-28 补录）

以下来源用于说明方法的公开出处、作者/机构、年份和功能。v13 的具体臂名、数据划分、指标和适配边界仍以本仓库 data/v13 CSV/JSON 为准。

| 主题 | 作者/机构与年份 | 主要功能 | 与 v13 的关系 | DOI / OpenReview / 官方仓 |
|---|---|---|---|---|
| Layer Normalization | Jimmy Lei Ba、Jamie Ryan Kiros、Geoffrey E. Hinton，2016 | 逐样本归一化并学习增益/偏置 | v13 Step1/Step2 的 NoLN、AffineLN 消融仅借鉴归一化定义，属于项目适配 | [arXiv:1607.06450](https://arxiv.org/abs/1607.06450)，[DOI](https://doi.org/10.48550/arXiv.1607.06450) |
| Norman19 Perturb-seq | Thomas M. Norman 等，2019 | 组合基因扰动与单细胞表达互作测量 | v13 Step5 使用其任务背景与未见组合边界，不把本项目指标归因于原论文 | [Science DOI 10.1126/science.aax4438](https://doi.org/10.1126/science.aax4438)，[数据说明](https://virtualcellmodels.cziscience.com/dataset/norman-osteosarcoma-immune-microenvironment) |
| Flow Matching for Generative Modeling | Yaron Lipman、Ricky T. Q. Chen、Heli Ben-Hamu、Maximilian Nickel、Matt Le，Meta AI/Weizmann，2023 | 以条件概率路径回归连续流向量场 | v13 Step3 的 CondFlowRes/GeoLA-Flow 只借鉴 flow matching 思路，属于项目适配 | [OpenReview](https://openreview.net/forum?id=PqvMRDCJT9t)，[arXiv:2210.02747](https://arxiv.org/abs/2210.02747) |
| PerturBench | Yan Wu、Esther Wershof、Sebastian M. Schmon 等，Altos Labs，2025 | 统一扰动数据、模型和多指标评测 | v13 Step3/Step4/Step6 的六背景比较参考其跨数据集和 MMD/排名分开报告原则 | [NeurIPS DOI 10.52202/085713-3225](https://doi.org/10.52202/085713-3225)，[arXiv:2408.10609](https://arxiv.org/abs/2408.10609)，[官方仓](https://github.com/altoslabs/perturbench) |
| GEARS | Yusuf Roohani、Kexin Huang、Jure Leskovec，2024 | 结合基因关系图预测未见单基因和多基因扰动 | 仅作为 Step4 外部神经基线背景，不等同于 DecoderOnly 结果 | [Nature Biotechnology DOI 10.1038/s41587-023-01905-6](https://doi.org/10.1038/s41587-023-01905-6)，[论文页](https://www.nature.com/articles/s41587-023-01905-6) |
| CPA | Mohammad Lotfollahi 等，2023 | 组合扰动自编码器，建模药物/基因组合响应 | Step5 的组合任务背景参考，Base_LA/C_AffineLN/N09 不是 CPA 复现 | [Molecular Systems Biology DOI 10.15252/msb.202211517](https://doi.org/10.15252/msb.202211517)，[PubMed](https://pubmed.ncbi.nlm.nih.gov/37154091/) |
| scGPT | Bowen Cui 等，2024 | 单细胞生成式预训练、扰动响应和反向任务 | Step4 DecoderOnly 跨架构讨论的外部背景，未写入本仓库分数 | [Nature Methods DOI 10.1038/s41592-024-02201-0](https://doi.org/10.1038/s41592-024-02201-0)，[官方仓](https://github.com/bowang-lab/scGPT) |
| Optimal Transport survey | Mokhtar Z. et al.，2022–2023 综述 | OT、Sinkhorn 和分布距离的理论背景 | 仅用于旧版 LA-FMM/Linear-Ridge 分布对照的概念说明，v13 不将其当作训练证据 | [Recent Advances in OT](https://arxiv.org/abs/2306.16156) |

### v13 项目适配与证据边界

C_AffineLN_StepEMA、N13–N16、GeoLA-Flow、DecoderOnly_NoLN_StepEMA、D_sub/D_tri/R_BC 审计、StepEMA 规则及所有 loss/geometry 图卡均为本项目适配或仓库内对照命名，未找到独立正式论文，页面已明确标注。目标仓库目前未发现 Step2_AffineLN、Step4/Step6 外部基线或 Step5 Norman19 的 trace.json/history CSV，因此只能保留已有 PNG 和缺口说明，不能生成伪造训练曲线。

# 全部真实训练/验证损失曲线与零训练诊断图索引（共 43 张高清 PNG）

[首页（GSE90063 12方向）](../../README.md#ranking) · [GSE211862 12方向](../../gse211862.md#ranking) · [历史9方向](../../small9.md#ranking) · [六背景84方向](../../contexts6.md#contexts) · [初筛漏斗](../../screening.md) · [散点图索引](../../plots/README.md) · [损失曲线索引](README.md) · [方法与出处](../../sources.md) · [指标定义](../../columns.md) · [数据与复算](../../data/README.md)

本页汇总 `byloss/plots/` 目录下全部 **43 张高清 PNG**：
- **16 张全量逐靶损失曲线表**：8 项正式训练方法（`Base`、`N09`、`N09a`、`N06`、`M11e`、`Stage2-CondFlowRes`、`09`、`10`）在双主库 12 方向 × 6 种子上的真实逐轮训练/验证曲线；
- **21 张门控 GPU 真实损失曲线表**：v12 Batch 2–7 全部 21 项 GPU 初筛候选的真实逐轮 `train_mse` / `val_mse`（含 `ema_val_mse`）曲线及 `best_epoch` 标注；
- **6 张纯 CPU / 冻结主干零训练真实诊断图**：`M01`、`M02`、`M03`、`TrackA-SoftVeto`、`LA-FMM`、`Linear-Ridge` 无 epoch 训练过程，绝不伪造训练曲线，改附真实落盘指标诊断图。

## 一、快速索引表

| 序号 | 曲线 / 诊断图标题 | 所属方法页 | 直接查看 | 数据来源与说明 |
|---:|---|---|---|---|
| 1 | 原版 LA（Base_Sealed） · GSE90063 12 方向×6 种子真实损失曲线 | [原版 LA（Base_Sealed）](../../methods/Base.md#curves) | [原图 PNG](GSE90063_Base.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 2 | 原版 LA（Base_Sealed） · GSE211862 12 方向×6 种子真实损失曲线 | [原版 LA（Base_Sealed）](../../methods/Base.md#curves) | [原图 PNG](GSE211862_Base.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 3 | N09 NoLN＋StepEMA · GSE90063 12 方向×6 种子真实损失曲线 | [N09 NoLN＋StepEMA](../../methods/N09.md#curves) | [原图 PNG](GSE90063_N09.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 4 | N09 NoLN＋StepEMA · GSE211862 12 方向×6 种子真实损失曲线 | [N09 NoLN＋StepEMA](../../methods/N09.md#curves) | [原图 PNG](GSE211862_N09.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 5 | N09a 仅去扰动 LN · GSE90063 12 方向×6 种子真实损失曲线 | [N09a 仅去扰动 LN](../../methods/N09a.md#curves) | [原图 PNG](GSE90063_N09a.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 6 | N09a 仅去扰动 LN · GSE211862 12 方向×6 种子真实损失曲线 | [N09a 仅去扰动 LN](../../methods/N09a.md#curves) | [原图 PNG](GSE211862_N09a.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 7 | N06 StepEMA · GSE90063 12 方向×6 种子真实损失曲线 | [N06 StepEMA](../../methods/N06.md#curves) | [原图 PNG](GSE90063_N06.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 8 | N06 StepEMA · GSE211862 12 方向×6 种子真实损失曲线 | [N06 StepEMA](../../methods/N06.md#curves) | [原图 PNG](GSE211862_N06.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 9 | M11e Decoder-Muon · GSE90063 12 方向×6 种子真实损失曲线 | [M11e Decoder-Muon](../../methods/M11e.md#curves) | [原图 PNG](GSE90063_M11e.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 10 | M11e Decoder-Muon · GSE211862 12 方向×6 种子真实损失曲线 | [M11e Decoder-Muon](../../methods/M11e.md#curves) | [原图 PNG](GSE211862_M11e.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 11 | Stage2_CondFlowRes · GSE90063 12 方向×6 种子真实损失曲线 | [Stage2_CondFlowRes](../../methods/Stage2-CondFlowRes.md#curves) | [原图 PNG](GSE90063_Stage2-CondFlowRes.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 12 | Stage2_CondFlowRes · GSE211862 12 方向×6 种子真实损失曲线 | [Stage2_CondFlowRes](../../methods/Stage2-CondFlowRes.md#curves) | [原图 PNG](GSE211862_Stage2-CondFlowRes.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 13 | 09 中心化 Sinkhorn · GSE90063 12 方向×6 种子真实损失曲线 | [09 中心化 Sinkhorn](../../methods/09.md#curves) | [原图 PNG](GSE90063_09.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 14 | 09 中心化 Sinkhorn · GSE211862 12 方向×6 种子真实损失曲线 | [09 中心化 Sinkhorn](../../methods/09.md#curves) | [原图 PNG](GSE211862_09.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 15 | 10 纯 Monge Gap* · GSE90063 12 方向×6 种子真实损失曲线 | [10 纯 Monge Gap*](../../methods/10.md#curves) | [原图 PNG](GSE90063_10.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 16 | 10 纯 Monge Gap* · GSE211862 12 方向×6 种子真实损失曲线 | [10 纯 Monge Gap*](../../methods/10.md#curves) | [原图 PNG](GSE211862_10.png) | 全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch） |
| 17 | M04（M04_Meta_6to1_Episodic）门控真实损失曲线 | [M04](../../methods/M04.md#curves) | [原图 PNG](gate_M04.png) | Batch2_GPU_v2 真实 trace 日志（圆点标 best_epoch） |
| 18 | M05（M05_PB_LogFC_Align）门控真实损失曲线 | [M05](../../methods/M05.md#curves) | [原图 PNG](gate_M05.png) | Batch2_GPU_v2 真实 trace 日志（圆点标 best_epoch） |
| 19 | M06（M06_GLS_CondBalance）门控真实损失曲线 | [M06](../../methods/M06.md#curves) | [原图 PNG](gate_M06.png) | Batch2_GPU_v2 真实 trace 日志（圆点标 best_epoch） |
| 20 | M07（M07_Algebraic_Closure）门控真实损失曲线 | [M07](../../methods/M07.md#curves) | [原图 PNG](gate_M07.png) | Batch2_GPU_v2 真实 trace 日志（圆点标 best_epoch） |
| 21 | M08（M08_DRIFT_SplitCell）门控真实损失曲线 | [M08](../../methods/M08.md#curves) | [原图 PNG](gate_M08.png) | Batch3_GPU 真实 trace 日志（圆点标 best_epoch） |
| 22 | M09（M09_ZeroAnchor_DeltaDec）门控真实损失曲线 | [M09](../../methods/M09.md#curves) | [原图 PNG](gate_M09.png) | Batch3_GPU 真实 trace 日志（圆点标 best_epoch） |
| 23 | M10（M10_Sinkhorn_OT_Pairing）门控真实损失曲线 | [M10](../../methods/M10.md#curves) | [原图 PNG](gate_M10.png) | Batch3_GPU 真实 trace 日志（圆点标 best_epoch） |
| 24 | M11（M11_Muon_Spectral）门控真实损失曲线 | [M11](../../methods/M11.md#curves) | [原图 PNG](gate_M11.png) | Batch3_GPU 真实 trace 日志（圆点标 best_epoch） |
| 25 | M12（M12_ASAM_SWA）门控真实损失曲线 | [M12](../../methods/M12.md#curves) | [原图 PNG](gate_M12.png) | Batch3_GPU 真实 trace 日志（圆点标 best_epoch） |
| 26 | M11a（M11a_Muon_DecEncOnly）门控真实损失曲线 | [M11a](../../methods/M11a.md#curves) | [原图 PNG](gate_M11a.png) | Batch4_v2_Clean 真实 trace 日志（圆点标 best_epoch） |
| 27 | M11c（M11c_Muon_SWA）门控真实损失曲线 | [M11c](../../methods/M11c.md#curves) | [原图 PNG](gate_M11c.png) | Batch4_v2_Clean 真实 trace 日志（圆点标 best_epoch） |
| 28 | N01（N01_GEARS_GraphProp）门控真实损失曲线 | [N01](../../methods/N01.md#curves) | [原图 PNG](gate_N01.png) | Batch5_Hard8_v2 真实 trace 日志（圆点标 best_epoch） |
| 29 | N02（N02_PertMix_Hypercube）门控真实损失曲线 | [N02](../../methods/N02.md#curves) | [原图 PNG](gate_N02.png) | Batch5_Hard8_v2 真实 trace 日志（圆点标 best_epoch） |
| 30 | N03（N03_CosineLR_EMA）门控真实损失曲线 | [N03](../../methods/N03.md#curves) | [原图 PNG](gate_N03.png) | Batch5_Hard8_v2 真实 trace 日志（圆点标 best_epoch） |
| 31 | N04（N04_SafeDecMuon_EMA）门控真实损失曲线 | [N04](../../methods/N04.md#curves) | [原图 PNG](gate_N04.png) | Batch5_Hard8_v2 真实 trace 日志（圆点标 best_epoch） |
| 32 | N05（N05_ZeroOrigin_PertCenter）门控真实损失曲线 | [N05](../../methods/N05.md#curves) | [原图 PNG](gate_N05.png) | Batch6_Hard8 真实 trace 日志（圆点标 best_epoch） |
| 33 | N07（N07_CleanPert_AdamW）门控真实损失曲线 | [N07](../../methods/N07.md#curves) | [原图 PNG](gate_N07.png) | Batch6_Hard8 真实 trace 日志（圆点标 best_epoch） |
| 34 | N08（N08_PseudoHuber_Recon）门控真实损失曲线 | [N08](../../methods/N08.md#curves) | [原图 PNG](gate_N08.png) | Batch6_Hard8 真实 trace 日志（圆点标 best_epoch） |
| 35 | N10（N10_ScheduleFree_Adam）门控真实损失曲线 | [N10](../../methods/N10.md#curves) | [原图 PNG](gate_N10.png) | Batch7_StepEMA_Plus 真实 trace 日志（圆点标 best_epoch） |
| 36 | N11（N11_StepEMA_MultiCtrl_K4）门控真实损失曲线 | [N11](../../methods/N11.md#curves) | [原图 PNG](gate_N11.png) | Batch7_StepEMA_Plus 真实 trace 日志（圆点标 best_epoch） |
| 37 | N12（N12_StepEMA_InputGeneDrop）门控真实损失曲线 | [N12](../../methods/N12.md#curves) | [原图 PNG](gate_N12.png) | Batch7_StepEMA_Plus 真实 trace 日志（圆点标 best_epoch） |
| 38 | LA＋FMM 零训练真实诊断图 | [LA＋FMM](../../methods/LA-FMM.md#curves) | [原图 PNG](diag_LA_FMM.png) | 冻结主干单变量边际残差后处理（无主干重训 epoch 损失日志），改附六背景方差比/LogVar MAE/MMD 真实欠离散诊断图。 |
| 39 | Linear-Ridge / DirectSub / Ctrl-Only 零训练真实诊断图 | [Linear-Ridge / DirectSub / Ctrl-Only](../../methods/Linear-Ridge.md#curves) | [原图 PNG](diag_Linear_Ridge.png) | 纯 CPU 闭式岭回归 / 代数减法 / 零信号对照（不存在 epoch 级迭代训练/验证损失曲线），改附六背景 Cosine / RMSE / same_r 真实诊断对比图。 |
| 40 | TrackA 无污染软否决 / 硬先验 零训练真实诊断图 | [TrackA 无污染软否决 / 硬先验](../../methods/TrackA-SoftVeto.md#curves) | [原图 PNG](diag_TrackA_SoftVeto.png) | Clean 正式版为冻结原版 Base 检查点的纯 CPU 潜空间锚定插值（无重训 epoch 损失曲线），改附 Clean 软否决/硬先验 vs Legacy 事故逐方向 ΔCosine 真实诊断图。 |
| 41 | M01_CIPHER_FDT 零训练真实诊断图 | [M01_CIPHER_FDT](../../methods/M01.md#curves) | [原图 PNG](diag_M01.png) | 纯 CPU 零训练方法（冻结 Base 检查点 + SVD 谱滤波网格选参），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `w*` 诊断图。 |
| 42 | M02_GenePT_STRING_LOO_Alpha 零训练真实诊断图 | [M02_GenePT_STRING_LOO_Alpha](../../methods/M02.md#curves) | [原图 PNG](diag_M02.png) | 纯 CPU 零训练方法（冻结 Base + GenePT/STRING LOO 网格选参），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `alpha*/source` 诊断图。 |
| 43 | M03_Zo1_KernelHead 零训练真实诊断图 | [M03_Zo1_KernelHead](../../methods/M03.md#curves) | [原图 PNG](diag_M03.png) | 纯 CPU 零训练方法（冻结 Base + 低秩核岭闭式求解），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `beta*` 诊断图。 |

## 二、正式训练方法全量损失曲线（16 张）

### 原版 LA（Base_Sealed） · GSE90063 12 方向×6 种子真实损失曲线

所属页面：[原版 LA（Base_Sealed）](../../methods/Base.md#curves) · [放大图](GSE90063_Base.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![原版 LA（Base_Sealed） · GSE90063 12 方向×6 种子真实损失曲线](GSE90063_Base.png)

### 原版 LA（Base_Sealed） · GSE211862 12 方向×6 种子真实损失曲线

所属页面：[原版 LA（Base_Sealed）](../../methods/Base.md#curves) · [放大图](GSE211862_Base.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![原版 LA（Base_Sealed） · GSE211862 12 方向×6 种子真实损失曲线](GSE211862_Base.png)

### N09 NoLN＋StepEMA · GSE90063 12 方向×6 种子真实损失曲线

所属页面：[N09 NoLN＋StepEMA](../../methods/N09.md#curves) · [放大图](GSE90063_N09.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![N09 NoLN＋StepEMA · GSE90063 12 方向×6 种子真实损失曲线](GSE90063_N09.png)

### N09 NoLN＋StepEMA · GSE211862 12 方向×6 种子真实损失曲线

所属页面：[N09 NoLN＋StepEMA](../../methods/N09.md#curves) · [放大图](GSE211862_N09.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![N09 NoLN＋StepEMA · GSE211862 12 方向×6 种子真实损失曲线](GSE211862_N09.png)

### N09a 仅去扰动 LN · GSE90063 12 方向×6 种子真实损失曲线

所属页面：[N09a 仅去扰动 LN](../../methods/N09a.md#curves) · [放大图](GSE90063_N09a.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![N09a 仅去扰动 LN · GSE90063 12 方向×6 种子真实损失曲线](GSE90063_N09a.png)

### N09a 仅去扰动 LN · GSE211862 12 方向×6 种子真实损失曲线

所属页面：[N09a 仅去扰动 LN](../../methods/N09a.md#curves) · [放大图](GSE211862_N09a.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![N09a 仅去扰动 LN · GSE211862 12 方向×6 种子真实损失曲线](GSE211862_N09a.png)

### N06 StepEMA · GSE90063 12 方向×6 种子真实损失曲线

所属页面：[N06 StepEMA](../../methods/N06.md#curves) · [放大图](GSE90063_N06.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![N06 StepEMA · GSE90063 12 方向×6 种子真实损失曲线](GSE90063_N06.png)

### N06 StepEMA · GSE211862 12 方向×6 种子真实损失曲线

所属页面：[N06 StepEMA](../../methods/N06.md#curves) · [放大图](GSE211862_N06.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![N06 StepEMA · GSE211862 12 方向×6 种子真实损失曲线](GSE211862_N06.png)

### M11e Decoder-Muon · GSE90063 12 方向×6 种子真实损失曲线

所属页面：[M11e Decoder-Muon](../../methods/M11e.md#curves) · [放大图](GSE90063_M11e.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![M11e Decoder-Muon · GSE90063 12 方向×6 种子真实损失曲线](GSE90063_M11e.png)

### M11e Decoder-Muon · GSE211862 12 方向×6 种子真实损失曲线

所属页面：[M11e Decoder-Muon](../../methods/M11e.md#curves) · [放大图](GSE211862_M11e.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![M11e Decoder-Muon · GSE211862 12 方向×6 种子真实损失曲线](GSE211862_M11e.png)

### Stage2_CondFlowRes · GSE90063 12 方向×6 种子真实损失曲线

所属页面：[Stage2_CondFlowRes](../../methods/Stage2-CondFlowRes.md#curves) · [放大图](GSE90063_Stage2-CondFlowRes.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![Stage2_CondFlowRes · GSE90063 12 方向×6 种子真实损失曲线](GSE90063_Stage2-CondFlowRes.png)

### Stage2_CondFlowRes · GSE211862 12 方向×6 种子真实损失曲线

所属页面：[Stage2_CondFlowRes](../../methods/Stage2-CondFlowRes.md#curves) · [放大图](GSE211862_Stage2-CondFlowRes.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![Stage2_CondFlowRes · GSE211862 12 方向×6 种子真实损失曲线](GSE211862_Stage2-CondFlowRes.png)

### 09 中心化 Sinkhorn · GSE90063 12 方向×6 种子真实损失曲线

所属页面：[09 中心化 Sinkhorn](../../methods/09.md#curves) · [放大图](GSE90063_09.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![09 中心化 Sinkhorn · GSE90063 12 方向×6 种子真实损失曲线](GSE90063_09.png)

### 09 中心化 Sinkhorn · GSE211862 12 方向×6 种子真实损失曲线

所属页面：[09 中心化 Sinkhorn](../../methods/09.md#curves) · [放大图](GSE211862_09.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![09 中心化 Sinkhorn · GSE211862 12 方向×6 种子真实损失曲线](GSE211862_09.png)

### 10 纯 Monge Gap* · GSE90063 12 方向×6 种子真实损失曲线

所属页面：[10 纯 Monge Gap*](../../methods/10.md#curves) · [放大图](GSE90063_10.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![10 纯 Monge Gap* · GSE90063 12 方向×6 种子真实损失曲线](GSE90063_10.png)

### 10 纯 Monge Gap* · GSE211862 12 方向×6 种子真实损失曲线

所属页面：[10 纯 Monge Gap*](../../methods/10.md#curves) · [放大图](GSE211862_10.png)

全量 72 组真实 train/val MSE 随 epoch 曲线（圆点标 best_epoch）

![10 纯 Monge Gap* · GSE211862 12 方向×6 种子真实损失曲线](GSE211862_10.png)

## 三、v12 Batch 2–7 门控 GPU 真实损失曲线（21 张）

### M04（M04_Meta_6to1_Episodic）门控真实损失曲线

所属页面：[M04](../../methods/M04.md#curves) · [放大图](gate_M04.png)

Batch2_GPU_v2 真实 trace 日志（圆点标 best_epoch）

![M04（M04_Meta_6to1_Episodic）门控真实损失曲线](gate_M04.png)

### M05（M05_PB_LogFC_Align）门控真实损失曲线

所属页面：[M05](../../methods/M05.md#curves) · [放大图](gate_M05.png)

Batch2_GPU_v2 真实 trace 日志（圆点标 best_epoch）

![M05（M05_PB_LogFC_Align）门控真实损失曲线](gate_M05.png)

### M06（M06_GLS_CondBalance）门控真实损失曲线

所属页面：[M06](../../methods/M06.md#curves) · [放大图](gate_M06.png)

Batch2_GPU_v2 真实 trace 日志（圆点标 best_epoch）

![M06（M06_GLS_CondBalance）门控真实损失曲线](gate_M06.png)

### M07（M07_Algebraic_Closure）门控真实损失曲线

所属页面：[M07](../../methods/M07.md#curves) · [放大图](gate_M07.png)

Batch2_GPU_v2 真实 trace 日志（圆点标 best_epoch）

![M07（M07_Algebraic_Closure）门控真实损失曲线](gate_M07.png)

### M08（M08_DRIFT_SplitCell）门控真实损失曲线

所属页面：[M08](../../methods/M08.md#curves) · [放大图](gate_M08.png)

Batch3_GPU 真实 trace 日志（圆点标 best_epoch）

![M08（M08_DRIFT_SplitCell）门控真实损失曲线](gate_M08.png)

### M09（M09_ZeroAnchor_DeltaDec）门控真实损失曲线

所属页面：[M09](../../methods/M09.md#curves) · [放大图](gate_M09.png)

Batch3_GPU 真实 trace 日志（圆点标 best_epoch）

![M09（M09_ZeroAnchor_DeltaDec）门控真实损失曲线](gate_M09.png)

### M10（M10_Sinkhorn_OT_Pairing）门控真实损失曲线

所属页面：[M10](../../methods/M10.md#curves) · [放大图](gate_M10.png)

Batch3_GPU 真实 trace 日志（圆点标 best_epoch）

![M10（M10_Sinkhorn_OT_Pairing）门控真实损失曲线](gate_M10.png)

### M11（M11_Muon_Spectral）门控真实损失曲线

所属页面：[M11](../../methods/M11.md#curves) · [放大图](gate_M11.png)

Batch3_GPU 真实 trace 日志（圆点标 best_epoch）

![M11（M11_Muon_Spectral）门控真实损失曲线](gate_M11.png)

### M12（M12_ASAM_SWA）门控真实损失曲线

所属页面：[M12](../../methods/M12.md#curves) · [放大图](gate_M12.png)

Batch3_GPU 真实 trace 日志（圆点标 best_epoch）

![M12（M12_ASAM_SWA）门控真实损失曲线](gate_M12.png)

### M11a（M11a_Muon_DecEncOnly）门控真实损失曲线

所属页面：[M11a](../../methods/M11a.md#curves) · [放大图](gate_M11a.png)

Batch4_v2_Clean 真实 trace 日志（圆点标 best_epoch）

![M11a（M11a_Muon_DecEncOnly）门控真实损失曲线](gate_M11a.png)

### M11c（M11c_Muon_SWA）门控真实损失曲线

所属页面：[M11c](../../methods/M11c.md#curves) · [放大图](gate_M11c.png)

Batch4_v2_Clean 真实 trace 日志（圆点标 best_epoch）

![M11c（M11c_Muon_SWA）门控真实损失曲线](gate_M11c.png)

### N01（N01_GEARS_GraphProp）门控真实损失曲线

所属页面：[N01](../../methods/N01.md#curves) · [放大图](gate_N01.png)

Batch5_Hard8_v2 真实 trace 日志（圆点标 best_epoch）

![N01（N01_GEARS_GraphProp）门控真实损失曲线](gate_N01.png)

### N02（N02_PertMix_Hypercube）门控真实损失曲线

所属页面：[N02](../../methods/N02.md#curves) · [放大图](gate_N02.png)

Batch5_Hard8_v2 真实 trace 日志（圆点标 best_epoch）

![N02（N02_PertMix_Hypercube）门控真实损失曲线](gate_N02.png)

### N03（N03_CosineLR_EMA）门控真实损失曲线

所属页面：[N03](../../methods/N03.md#curves) · [放大图](gate_N03.png)

Batch5_Hard8_v2 真实 trace 日志（圆点标 best_epoch）

![N03（N03_CosineLR_EMA）门控真实损失曲线](gate_N03.png)

### N04（N04_SafeDecMuon_EMA）门控真实损失曲线

所属页面：[N04](../../methods/N04.md#curves) · [放大图](gate_N04.png)

Batch5_Hard8_v2 真实 trace 日志（圆点标 best_epoch）

![N04（N04_SafeDecMuon_EMA）门控真实损失曲线](gate_N04.png)

### N05（N05_ZeroOrigin_PertCenter）门控真实损失曲线

所属页面：[N05](../../methods/N05.md#curves) · [放大图](gate_N05.png)

Batch6_Hard8 真实 trace 日志（圆点标 best_epoch）

![N05（N05_ZeroOrigin_PertCenter）门控真实损失曲线](gate_N05.png)

### N07（N07_CleanPert_AdamW）门控真实损失曲线

所属页面：[N07](../../methods/N07.md#curves) · [放大图](gate_N07.png)

Batch6_Hard8 真实 trace 日志（圆点标 best_epoch）

![N07（N07_CleanPert_AdamW）门控真实损失曲线](gate_N07.png)

### N08（N08_PseudoHuber_Recon）门控真实损失曲线

所属页面：[N08](../../methods/N08.md#curves) · [放大图](gate_N08.png)

Batch6_Hard8 真实 trace 日志（圆点标 best_epoch）

![N08（N08_PseudoHuber_Recon）门控真实损失曲线](gate_N08.png)

### N10（N10_ScheduleFree_Adam）门控真实损失曲线

所属页面：[N10](../../methods/N10.md#curves) · [放大图](gate_N10.png)

Batch7_StepEMA_Plus 真实 trace 日志（圆点标 best_epoch）

![N10（N10_ScheduleFree_Adam）门控真实损失曲线](gate_N10.png)

### N11（N11_StepEMA_MultiCtrl_K4）门控真实损失曲线

所属页面：[N11](../../methods/N11.md#curves) · [放大图](gate_N11.png)

Batch7_StepEMA_Plus 真实 trace 日志（圆点标 best_epoch）

![N11（N11_StepEMA_MultiCtrl_K4）门控真实损失曲线](gate_N11.png)

### N12（N12_StepEMA_InputGeneDrop）门控真实损失曲线

所属页面：[N12](../../methods/N12.md#curves) · [放大图](gate_N12.png)

Batch7_StepEMA_Plus 真实 trace 日志（圆点标 best_epoch）

![N12（N12_StepEMA_InputGeneDrop）门控真实损失曲线](gate_N12.png)

## 四、纯 CPU / 冻结主干零训练真实诊断图（6 张，无 epoch 曲线）

### LA＋FMM 零训练真实诊断图

所属页面：[LA＋FMM](../../methods/LA-FMM.md#curves) · [放大图](diag_LA_FMM.png)

冻结主干单变量边际残差后处理（无主干重训 epoch 损失日志），改附六背景方差比/LogVar MAE/MMD 真实欠离散诊断图。

![LA＋FMM 零训练真实诊断图](diag_LA_FMM.png)

### Linear-Ridge / DirectSub / Ctrl-Only 零训练真实诊断图

所属页面：[Linear-Ridge / DirectSub / Ctrl-Only](../../methods/Linear-Ridge.md#curves) · [放大图](diag_Linear_Ridge.png)

纯 CPU 闭式岭回归 / 代数减法 / 零信号对照（不存在 epoch 级迭代训练/验证损失曲线），改附六背景 Cosine / RMSE / same_r 真实诊断对比图。

![Linear-Ridge / DirectSub / Ctrl-Only 零训练真实诊断图](diag_Linear_Ridge.png)

### TrackA 无污染软否决 / 硬先验 零训练真实诊断图

所属页面：[TrackA 无污染软否决 / 硬先验](../../methods/TrackA-SoftVeto.md#curves) · [放大图](diag_TrackA_SoftVeto.png)

Clean 正式版为冻结原版 Base 检查点的纯 CPU 潜空间锚定插值（无重训 epoch 损失曲线），改附 Clean 软否决/硬先验 vs Legacy 事故逐方向 ΔCosine 真实诊断图。

![TrackA 无污染软否决 / 硬先验 零训练真实诊断图](diag_TrackA_SoftVeto.png)

### M01_CIPHER_FDT 零训练真实诊断图

所属页面：[M01_CIPHER_FDT](../../methods/M01.md#curves) · [放大图](diag_M01.png)

纯 CPU 零训练方法（冻结 Base 检查点 + SVD 谱滤波网格选参），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `w*` 诊断图。

![M01_CIPHER_FDT 零训练真实诊断图](diag_M01.png)

### M02_GenePT_STRING_LOO_Alpha 零训练真实诊断图

所属页面：[M02_GenePT_STRING_LOO_Alpha](../../methods/M02.md#curves) · [放大图](diag_M02.png)

纯 CPU 零训练方法（冻结 Base + GenePT/STRING LOO 网格选参），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `alpha*/source` 诊断图。

![M02_GenePT_STRING_LOO_Alpha 零训练真实诊断图](diag_M02.png)

### M03_Zo1_KernelHead 零训练真实诊断图

所属页面：[M03_Zo1_KernelHead](../../methods/M03.md#curves) · [放大图](diag_M03.png)

纯 CPU 零训练方法（冻结 Base + 低秩核岭闭式求解），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `beta*` 诊断图。

![M03_Zo1_KernelHead 零训练真实诊断图](diag_M03.png)

[首页（GSE90063 12方向）](../../README.md#ranking) · [GSE211862 12方向](../../gse211862.md#ranking) · [历史9方向](../../small9.md#ranking) · [六背景84方向](../../contexts6.md#contexts) · [初筛漏斗](../../screening.md) · [散点图索引](../../plots/README.md) · [损失曲线索引](README.md) · [方法与出处](../../sources.md) · [指标定义](../../columns.md) · [数据与复算](../../data/README.md)

- [HardPrior-Trainable train/validation loss](hardprior_trainable_loss.png)

![HardPrior-Trainable train validation loss](hardprior_trainable_loss.png)

## v13 loss trace 状态

v13 Step2 AffineLN、Step4/Step6 外部官方神经基线和 Step5 Norman19 页面需要从真实 trace.json/history CSV 生成 train/val loss 曲线卡。当前仓库只找到 data/hardprior_train_history.csv，未找到上述运行目录的 trace/history 文件，因此不添加推测曲线。已有 v13 PNG 仅作为几何、柱状或散点证据，缺口已在对应专题页和 sources.md 登记。

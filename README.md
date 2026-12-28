# LatentAdditive · N09 NoLN＋StepEMA 与 Norman19 结果边界

## 三个已实锤的模型漏洞与核心发现

| 点击查看原理、证据与反例 | 实验中观察到的核心现象 |
|---|---|
| **[新机制 / 漏洞一 · 扰动编码器 LayerNorm 破坏剂量缩放](diagnostics/pert-encoder-layernorm.md)** | 原版 `pert_encoder` 含两层无仿射 `LayerNorm`，将不同组合阶数的扰动向量强行投影到定长球面，破坏三靶到单靶的缩放与可加性。移除两层 LN 并结合 StepEMA（**N09**）实现 2×2 超加性协同，并在 **6 背景 84 方向**中取得 68/84 向 Cosine 上涨、6/6 背景 RMSE 下降。 |
| **[漏洞二 · 减法失效与零训练失败预警](diagnostics/target-specificity.md)** | 仅凭训练可见条件计算的减法分歧度 `D_sub` 与三元组分歧度 `D_tri` 即可在**不训练模型、不接触测试集**的情况下预警单靶零测失败（主 24 向 `D_tri` ρ=0.742 / AUROC=0.806；新 60 向 `D_sub` ρ=0.719 / AUROC=0.834），并证伪了存在背景内辛普森悖论的 `R_BC`。 |
| **[漏洞三 · 批内方差坍缩与条件残差流](diagnostics/within-batch-variance.md)** | 原版批内方差比在两主库仅 3.91×10⁻⁷ 与 8.84×10⁻⁸。冻结主干均值、在 PCA 残差空间叠加 `Stage2_CondFlowRes` 在 **6/6 背景**的基因方差谱相关 `var_r` 与 Top-50 协方差误差 `cov Fro` 均优于零训练 `MeanCorr` 与 `LA+FMM`，同时保持 Cosine 与 RMSE 不退步。 |

以上诊断覆盖 **2 个主基准背景（24 方向 × 6 种子）** 与 **4 个全新独立生物背景（60 方向 × 3 种子）**，共计 **6 大生物背景、84 个单靶零测方向**。全部正式结果与小规模门控初筛（[初筛漏斗](screening.md)）严格分表分页面，所有数字均由仓库内 [data/](data/README.md) 原始逐组 CSV 自动生成并经 [verify.py](verify.py) 复算核验。

[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [散点图索引](plots/README.md) · [损失曲线索引](byloss/plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

<a id="ranking"></a>

## 核心总览一 · GSE90063 全部 12 方向正式配对排名

**① 对照与扰动输入 → ② 两个 MLP 提取特征 → ③ 逐维相加 → ④ 原 MLP 解码 → ⑤ 扰动后基因表达**。⑥ 表示训练损失、优化器或参数平均更新。

4 个三靶组合各轮流隐藏一个单靶，共 12 个方向 × 6 个随机种子（42、314、2718、51735、44345、37769），按 7 个捕获批次等权评分。被隐藏单靶在训练和验证阶段均为 0 个细胞。

- 原版封存基线（`Base_Sealed`）Cosine logFC 为 **0.713501**，RMSE 为 **0.098212**。
- **跨双库一致主干突破**：[N09 NoLN＋StepEMA](methods/N09.md) 在 GSE90063 达到 **0.722627**（**+0.009126**，11/12 方向上涨，RMSE 降至 **0.096589**），同时在 [GSE211862](gse211862.md#ranking) 亦达到 **0.676958**（**+0.008051**，RMSE 降至 **0.107532**），是唯一在双主库与四新背景同步改善均值方向与表达幅度的主干改动。
- **反例与双库分裂如实披露**：`TrackA 无污染硬先验` 在 GSE90063 虽达 0.728108，但在 GSE211862 暴跌 -0.066434；`M11e Decoder-Muon` 旧 4 折初筛过线，全量 144 组双库均退步（FAIL_GATE）；`10 纯 Monge Gap` 固定 16 步边缘误差超限（门控未通过）。
- **分布与方向分开看**：`Stage2_CondFlowRes`（MMD **0.425464**）与 `MeanCorr`（MMD **0.403629**）均把 MMD PCA 压低超 92% 且不改均值；高阶分布保真（`var_r`、`cov Fro`、`Top-50 W1`）详见 [六背景 84 方向分布表](contexts6.md#dist)。

🟩 v12 主干/优化突破　🟦 条件残差流　🟧 分布后处理/外部流匹配　🟪 先验与 Phase 1 收官　🟨 外部透明基线　🟥 全量失败/门控未过反例　⬜ 原版基线。按 **Cosine logFC** 降序，粗体为各列最优。

| 方法或对照 | [改动位置](columns.md#position) | [Cosine logFC ↑](columns.md#cosine-logfc) | [MMD PCA ↓](columns.md#mmd-pca) | [RMSE ↓](columns.md#rmse) | [较原版 Δ](columns.md#delta) | [上涨方向](columns.md#directions-up) | [取舍与依据](columns.md#interpretation) | 针对的漏洞 |
|---|---|---:|---:|---:|---:|---:|---|---|
| 🟪 [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md#hard-prior) | ② 潜空间锚定 | **0.728108** | 5.705197 | **0.094441** | **+0.014609** | 11/12 | GSE90063 达 +0.0146（胜数 19/72），但 GSE211862 暴跌 -0.0664（双库反向）。 | [减法失效](diagnostics/target-specificity.md)（静态先验） |
| 🟩 [N09 NoLN＋StepEMA](methods/N09.md) | ②＋⑥ | 0.722627 | 5.741497 | 0.096589 | +0.009126 | 11/12 | 2×2 消融最优；双库 Cosine↑、RMSE↓ 同步改善，唯一通过 6 背景 84 向泛化。 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md) |
| 🟩 [N09a 仅去扰动 LN](methods/N09a.md) | ② 扰动编码 | 0.718191 | 5.736329 | 0.096973 | +0.004691 | 7/12 | 单独移除 pert_encoder 两层 LN；双库 RMSE 大降，GSE211862 单用 Cosine 略降。 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md) |
| 🟪 [TrackA 无污染软否决](methods/TrackA-SoftVeto.md#soft-veto) | ② 潜空间锚定 | 0.718164 | 5.741207 | 0.097059 | +0.004665 | **12/12** | 冻结 Base＋STRING v12 无污染软否决；GSE90063 +0.0047，GSE211862 -0.0027。 | [减法失效](diagnostics/target-specificity.md)（静态先验） |
| 🟩 [N06 StepEMA](methods/N06.md) | ⑥ 参数平均 | 0.714225 | 5.762455 | 0.098462 | +0.000724 | 7/12 | 同 fit.py 步级 EMA；GSE211862 Cosine↑ 显著，双库 RMSE 均微升。 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md)（优化稳定） |
| ⬜ [原版 LA（Base_Sealed）](methods/Base.md) | ①–⑤ | 0.713501 | 5.754629 | 0.098212 | — | — | 共同封存基线；保留原双编码器（含两层 LN）、潜向量相加与原解码器。 | 原版基线 |
| 🟦 [Stage2_CondFlowRes](methods/Stage2-CondFlowRes.md) | ⑤ 条件残差流 | 0.713499 | 0.425464 | 0.098212 | +0.000000 | 8/12 | 冻结原均值，PCA 残差流恢复协方差与 W1，6/6 背景 var_r 与 cov Fro 胜 MeanCorr。 | [方差坍缩](diagnostics/within-batch-variance.md) |
| 🟧 [Base＋MeanCorr](methods/Stage2-CondFlowRes.md#meancorr) | ⑤ 零训练校正 | 0.713499 | 0.403629 | 0.098212 | +0.000000 | 5/12 | 零训练复用对照中心化残差并校均；MMD 降 93%，不改靶点方向。 | [方差坍缩](diagnostics/within-batch-variance.md)（零训练对照） |
| 🟧 [LA＋FMM（非负校均）](methods/LA-FMM.md#fmm-nonneg) | ⑤ 分布校正 | 0.713499 | 1.230627 | 0.098212 | +0.000000 | 6/12 | 单变量边际流匹配加非负校均；方差比仅 0.14–0.16，MMD 弱于 MeanCorr。 | [方差坍缩](diagnostics/within-batch-variance.md)（外部方法） |
| 🟥 [M11e Decoder-Muon](methods/M11e.md) | ⑥ 优化器 | 0.711330 | 5.755655 | 0.098549 | -0.002171 | 5/12 | 旧 4 折初筛过线，全量 144 组双库均低于 Base（反例 FAIL_GATE）。 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md)（全量反例） |
| 🟪 [09 中心化 Sinkhorn](methods/09.md) | ⑥ OT 损失 | 0.707090 | 5.764358 | 0.099608 | -0.006411 | 2/12 | Phase 1 收官 4A；GSE211862 +0.0059，GSE90063 四项全退，方差比仍 4.2e-7。 | [方差坍缩](diagnostics/within-batch-variance.md)（Phase 1 收官） |
| 🟥 [10 纯 Monge Gap*](methods/10.md) | ⑥ OT 损失 | 0.702961 | 4.974244 | 0.109088 | -0.010539 | 3/12 | Phase 1 收官 4B；固定 16 步 144/144 组边缘误差超限（门控未通过），双库 Cosine 均降。 | [方差坍缩](diagnostics/within-batch-variance.md)（门控未过） |
| 🟧 [LA＋FMM（原始）](methods/LA-FMM.md#fmm-raw) | ⑤ 分布校正 | 0.693749 | 1.227463 | 0.103608 | -0.019750 | 0/12 | 未做非负与均值回调；存在负表达条目且双库 Cosine/RMSE 退步。 | [方差坍缩](diagnostics/within-batch-variance.md)（外部方法） |
| 🟨 [Linear-Ridge（校均）](methods/Linear-Ridge.md) | 外部透明基线 | 0.660883 | **0.374448** | 0.102221 | -0.052616 | 0/12 | 可见条件岭回归线性可加基线＋校均；全基因 Cosine 弱于 LA，GSE90063 same_r 较高。 | [减法失效](diagnostics/target-specificity.md)（外部基线） |
| 🟨 [Ctrl-Only 对照](methods/Linear-Ridge.md#ctrl-only) | 外部下界 | -0.020895 | 0.503848 | 0.140805 | -0.752757 | 0/12 | 直接以同批训练对照作预测；Cosine 接近 0，用作零信号下界。 | 零扰动下界 |

注：各子线 `Base` 参照均已与封存基线对齐（最大复算差 < 2×10⁻⁶；其中 `main24_v8_all10_groups.csv` 中 `Base` Cosine 为 0.713499，与 `Base_Sealed` 0.713501 的浮点差为 1.8×10⁻⁶，表中 Δ 均按各自同批精确配对 `Base` 计算）。另 `Ctrl-Only` 在 GSE90063 有 12/72 组因预测与对照完全重合导致 logFC 向量为零范数（Cosine 为 NaN），其均值与配对 Δ 均按其余 60 组有效配对计算。

<a id="factorial"></a>

## 核心总览二 · N09 2×2 因子消融与超加性协同（576 组）

为了拆解 **移除 `pert_encoder` 两层无仿射 LayerNorm（NoLN）** 与 **步级参数指数平均（StepEMA）** 的各自贡献与交互作用，在主 24 方向 × 6 种子上完成了完整 2×2 因子消融（4 臂 × 144 组 = 576 组），并采用修正 `z['target']` 口径测量扰动潜向量几何：

| 配置 | 去扰动 LN | StepEMA | GSE90063 Cos ↑ (Δ) | GSE90063 RMSE ↓ | GSE90063 ratio3:1 | GSE211862 Cos ↑ (Δ) | GSE211862 RMSE ↓ | GSE211862 add_err ↓ |
|---|:---:|:---:|---:|---:|---:|---:|---:|---:|
| [Base（原版，含 LN，无 EMA）](methods/Base.md) | × | × | 0.713501 (—) | 0.098212 | 1.9645 | 0.668908 (—) | 0.113508 | 0.7488 |
| [N06（仅 StepEMA）](methods/N06.md) | × | ✓ | 0.714225 (+0.000724) | 0.098462 | 1.9681 | 0.677415 (+0.008507) | 0.114105 | 0.7800 |
| [N09a（仅去扰动 LN）](methods/N09a.md) | ✓ | × | 0.718191 (+0.004691) | 0.096973 | 2.5546 | 0.666449 (-0.002459) | 0.107944 | 0.5636 |
| **[N09（NoLN ＋ StepEMA）](methods/N09.md)** | ✓ | ✓ | 0.722627 (+0.009126) | 0.096589 | 2.6210 | 0.676958 (+0.008051) | 0.107532 | 0.5545 |

- **超加性协同**：在 GSE90063 上，单独加 `StepEMA`（N06）仅 +0.000724、单独 `NoLN`（N09a）+0.004691，二者之和为 +0.005415，而组合 **N09 实测 +0.009126**（超加性交互项 **+0.003711**，配对 Wilcoxon `p = 3.05e-8`，62/72 组胜出）。在 GSE211862 上，单用 `NoLN` 为 -0.002459（RMSE 显著降 -0.005564），叠加 `StepEMA` 后 **N09 达 +0.008051**（交互项 **+0.002003**，RMSE 再降至 **-0.005976**）。
- **机制定位**：`NoLN` 解除两层球面归一化后，GSE90063 三靶/单靶范数比由 1.96 恢复至 **2.62**（逼近线性 3:1），GSE211862 组合可加性相对误差由 0.749 降至 **0.555**（降幅 **25.9%**）；`StepEMA` 稳定无 LN 后的优化轨迹，抑制单靶 `Pou5f1` 震荡。详见 [漏洞一 / 新机制诊断](diagnostics/pert-encoder-layernorm.md)。

> **结果图入口**：[查看 2×2 因子消融与几何结果图](diagnostics/pert-encoder-layernorm.md#figures) · [在 N09 方法页查看散点图与损失曲线](methods/N09.md#figures) · [全部损失曲线索引（43 张）](byloss/plots/README.md) · [全部散点图与结果图索引（40 张）](plots/README.md)

<a id="contexts-overview"></a>

## 核心总览三 · 六大生物背景 × 84 方向跨背景全景摘要

在锁定 `N09` 与 `Stage2_CondFlowRes` 方案后，扩展至 **4 个全新独立生物背景（60 方向）** 进行外推验证。完整三表（含 6 背景分布保真对比、方向 C 零训练预警与全部最差方向反例）见 [六背景 84 方向全景页](contexts6.md#contexts)。

| 生物背景 | 规模与种子 | Base Cos ↑ | N09 Cos ↑ | ΔCosine ↑ | ΔRMSE ↓ | 上涨方向 | 胜公共均值 (Base→N09) | 范数比 3:1 (Base→N09) | 可加误差 (Base→N09) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSE90063 主库（BMDC） | 12 向 · 6种子 (72组) | 0.713501 | 0.722627 | +0.009126 | -0.001622 | 11/12 | 9→14/72 | 1.96→2.62 | 0.482→0.549 |
| GSE211862 主库（hESC） | 12 向 · 6种子 (72组) | 0.668908 | 0.676958 | +0.008051 | -0.005976 | 8/12 | 72→72/72 | 1.37→1.37 | 0.749→0.555 |
| GSE211862 rep1 24h | 12 向 · 3对齐种子 (36组) | 0.610708 | 0.632032 | +0.021324 | -0.004776 | 7/12 | 36→36/36 | 1.38→1.42 | 0.976→0.708 |
| GSE211862 rep1 72h | 12 向 · 3对齐种子 (36组) | 0.572949 | 0.573071 | +0.000122 | -0.002888 | 7/12 | 36→36/36 | 1.32→1.38 | 0.751→0.653 |
| GSE90063 BMDC LPS 3h* | 18 向 · 3对齐种子 (54组) | 0.465118 | 0.498730 | +0.033612 | -0.001716 | 18/18 | 16→7/54 | 2.82→4.12 | 0.581→0.727 |
| GSE90063 K562 13d | 18 向 · 3对齐种子 (54组) | 0.074173 | 0.205539 | +0.131367 | -0.005171 | 17/18 | 18→17/54 | 2.41→3.92 | 0.788→0.743 |
| **四新背景合计（all60）** | 60 向 · 3对齐种子 (180组) | 0.398519 | 0.452301 | +0.053783 | -0.003599 | **49/60** | 106→96/180 | — | — |
| **六背景等向合并（all84）** | 84 方向等权 (324配对组) | 0.482143 | 0.523013 | +0.040870 | -0.003656 | **68/84** | 187→182/324 | — | — |

\* **如实披露反例边界**：在 `GSE90063 BMDC LPS 3h` 上，N09 的 Cosine logFC 18/18 方向全胜（+0.033612）且 RMSE 下降，但 **胜公共均值由 16/54 降至 7/54**，`same_r` 微降 -0.003566；在主库 `GSE211862` 的 `panel1/2_Pou5f1` 上 N09 仍存在约 -0.017 的负波动。因此 N09 改善了整体扰动方向与幅度，但**尚未单独根除弱效应/强共线靶点的单靶可辨识性问题**。

> **结果图入口**：[查看六背景 84 方向结果图（N09 / 分布保真 / 方向 C）](contexts6.md#figures) · [全部散点图与结果图索引（40 张）](plots/README.md)

## Norman19：N09 NoLN＋StepEMA 结果与 DECO 对照边界

Norman19 是独立于 GSE90063 与 GSE211862 的 Perturb-seq 数据集。本仓库按 `data/v13/norman19_actual_splits_verified.json` 锁定拆分，并在同一口径下记录原版 LatentAdditive 与 N09。N09 去除 `pert_encoder` 的 LayerNorm，再加入 StepEMA；`Base_LA_Official` 保留原版两路编码器、潜在特征相加和原解码器，可作为本仓库“普通 add”对照。仓库没有另一个独立命名为 `ordinary_add` 的 Norman19 行，因此不另造对照。

- **Forward_Combo**：27 个未见双扰动测试条件，`step5_groups.csv` 中每个方法 81 行（3 个种子）。
- **Reverse_Single**：15 个未见单靶测试条件，每个方法 45 行（3 个种子）。
- 结果表、几何审计、配对检验和拆分 JSON 均保留在 [Norman19 详情页](norman19.md) 与 [`data/v13/`](data/v13/step5_groups.csv)；这里的数字只复述现有 CSV/JSON，不接触隐藏测试真值。

| 任务 | 方法 | 行数 | Cosine logFC | RMSE | MMD PCA | same_r | 胜公共均值 |
|---|---|---:|---:|---:|---:|---:|---:|
| Forward_Combo | `Base_LA_Official` | 81 | 0.809679 | 0.064207 | 8.663626 | 0.863423 | 0.975309 |
| Forward_Combo | `N09a_NoLN_Only` | 81 | 0.793237 | 0.068781 | 8.768424 | 0.825005 | 0.938272 |
| Forward_Combo | `N09_NoLN_StepEMA` | 81 | 0.823045 | 0.065673 | 8.763905 | 0.841330 | 0.938272 |
| Reverse_Single | `Base_LA_Official` | 45 | 0.736854 | 0.062247 | 7.271093 | 0.797998 | 0.911111 |
| Reverse_Single | `N09a_NoLN_Only` | 45 | 0.775699 | 0.057855 | 7.189748 | 0.815654 | 0.977778 |
| Reverse_Single | `N09_NoLN_StepEMA` | 45 | 0.806517 | 0.057627 | 7.230599 | 0.821651 | 1.000000 |

这些均值来自现有 `step5_groups.csv` 的方法行，不能把单一指标或单一任务写成总体优越。N09、N09a、原版 Base 之间的逐条件统计和反例仍以 [`step5_pairwise_tests.json`](data/v13/step5_pairwise_tests.json) 及图表为准。

### DECO 的出处、对照数据和指标

- 论文中的 **DECO** 全名是 *De-correlating expression in gene-set analysis*，作者 Dougu Nam，*Bioinformatics* 26(18):i511–i516（2010），DOI [10.1093/bioinformatics/btq380](https://doi.org/10.1093/bioinformatics/btq380)。[Oxford 原文](https://academic.oup.com/bioinformatics/article/26/18/i511/205888) 与 [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC2935420/) 均说明它通过基因集表达相关结构的去相关来校正 GSA 偏差，论文给出的程序地址为 `ftp://deco.nims.re.kr/pub`。
- DECO 的论文对照是模拟及真实基因表达的**基因集分析**，报告经验 P 值、灵敏度和特异度等 GSA 结果。它不是本仓库这种细胞级扰动响应预测器，论文也没有使用 Norman19 的固定拆分或本页的 Cosine logFC、RMSE、MMD PCA、same_r、var_r、cov Fro、Top-50 W1 指标。
- 远程仓库的 `data/v13/step5_groups.csv`、`step5_condition_means.csv`、`step5_pairwise_tests.json` 及历史报告中都没有 DECO 方法行、Norman19 DECO 预测值或同一测试条件上的官方实现输出。因此当前只能给出 `Base_LA_Official`/N09 的仓库内结果，**不能声称 N09 或普通 add 优于或劣于 DECO，也不能填入 DECO 数字**。需要同一 Norman19 拆分、同一预测输出和预先锁定的共同指标后，才有资格做跨方法比较。
## 发布范围与历史衔接

- **归档时间范围**：2026-12-25 之后新增并通过审计的正式实验成果，涵盖：v12 Cosine 漏斗全记录与 Stage 3–7（含 2×2 因子消融与 4 新背景 60 向泛化）、v8 Stage 1（主 24 向 10 法纯 CPU 同口径与方向 C 严格统计）及 Stage 3（4 新背景 7 臂分布保真与方向 C 60 向复现）、v7 Track A（静态 STRING v12 先验无污染软否决与事故对照）、以及衔接上一版缺失的 Phase 1 收官两项（`09 中心化 Sinkhorn` 与 `10 纯 Monge Gap`）。
- **上一版仓库（只读对照，未改动）**：Phase 1 前 9 项候选、历史 B1/B2/A2/BaseFT/BaseBB 及逐轮损失曲线见 [myc961/latent-additive-dual-benchmark](https://github.com/myc961/latent-additive-dual-benchmark)。
- **证据边界**：本仓库全部主基准与四新背景实验均固定划分、固定随机种子与锁定选轮规则，训练与调参不接触隐藏测试真值；但在历史两主库上开展的多轮候选筛选具有探索性边界，故特设 4 个全新独立背景（Stage 7 / v8 Stage 3）检验锁定方案的外推稳健性。

## 指标不是同一个生物学问题

请先阅读 [列名、计算公式与证据边界](columns.md#指标的生物学含义与证据边界)。**Cosine logFC** 评价隐藏单靶 2,000 基因表达变化方向，**RMSE** 评价平均表达谱幅度误差，**MMD PCA / var_r / cov Fro / Top-50 W1** 评价预测单细胞群体的分布异质性与协方差结构，**same_r 与胜公共均值** 评价隐藏单靶相对同组其他靶点的独有特异性。任何单一指标改善都不能替代完整结论：例如 `MeanCorr` 将 MMD PCA 降低 93% 却几乎不改 Cosine，`N09` 在 `BMDC 3h` 上 Cosine 全胜 18/18 向却使胜公共均值由 16→7。所有指标必须与反例一同解读。

[GSE211862 12方向](gse211862.md#ranking) · [历史9方向](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [结果图索引](plots/README.md) · [方法与出处](sources.md) · [数据与复算](data/README.md) · [返回表首](#ranking)


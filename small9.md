# GSE90063 · 历史 9 方向子集（P2–P4 分层复核）

## 三个已实锤的模型漏洞与核心发现

| 点击查看原理、证据与反例 | 实验中观察到的核心现象 |
|---|---|
| **[新机制 / 漏洞一 · 扰动编码器 LayerNorm 破坏剂量缩放](diagnostics/pert-encoder-layernorm.md)** | 原版 `pert_encoder` 含两层无仿射 `LayerNorm`，将不同组合阶数的扰动向量强行投影到定长球面，破坏三靶到单靶的缩放与可加性。移除两层 LN 并结合 StepEMA（**N09**）实现 2×2 超加性协同，并在 **6 背景 84 方向**中取得 68/84 向 Cosine 上涨、6/6 背景 RMSE 下降。 |
| **[漏洞二 · 减法失效与零训练失败预警](diagnostics/target-specificity.md)** | 仅凭训练可见条件计算的减法分歧度 `D_sub` 与三元组分歧度 `D_tri` 即可在**不训练模型、不接触测试集**的情况下预警单靶零测失败（主 24 向 `D_tri` ρ=0.742 / AUROC=0.806；新 60 向 `D_sub` ρ=0.719 / AUROC=0.834），并证伪了存在背景内辛普森悖论的 `R_BC`。 |
| **[漏洞三 · 批内方差坍缩与条件残差流](diagnostics/within-batch-variance.md)** | 原版批内方差比在两主库仅 3.91×10⁻⁷ 与 8.84×10⁻⁸。冻结主干均值、在 PCA 残差空间叠加 `Stage2_CondFlowRes` 在 **6/6 背景**的基因方差谱相关 `var_r` 与 Top-50 协方差误差 `cov Fro` 均优于零训练 `MeanCorr` 与 `LA+FMM`，同时保持 Cosine 与 RMSE 不退步。 |

本页保留历史 P2–P4 九方向子集（每项 9 方向 × 6 种子 = 54 组），供与上一版仓库口径复核。该子集包含在 [GSE90063 全部 12 方向](README.md#ranking)内，不作为独立样本累加。

[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [散点图索引](plots/README.md) · [损失曲线索引](byloss/plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

<a id="ranking"></a>

## GSE90063 · 历史 9 方向子集 · 合并评分

- 原版 `Base_Sealed` Cosine logFC 为 **0.717754**，RMSE 为 **0.097151**。
- **[N09 NoLN＋StepEMA](methods/N09.md)** 在 P2–P4 上达到 **0.727294**（**+0.009540**，8/9 方向上涨，47/54 组胜出，RMSE 降至 **0.095315**），显著优于单用 StepEMA 的 [N06](methods/N06.md)（0.716433，-0.001320）。

🟩 v12 主干/优化突破　🟦 条件残差流　🟧 分布后处理/外部流匹配　🟪 先验与 Phase 1 收官　🟨 外部透明基线　🟥 全量失败/门控未过反例　⬜ 原版基线。按 **Cosine logFC** 降序，粗体为各列最优。

| 方法或对照 | [改动位置](columns.md#position) | [Cosine logFC ↑](columns.md#cosine-logfc) | [MMD PCA ↓](columns.md#mmd-pca) | [RMSE ↓](columns.md#rmse) | [较原版 Δ](columns.md#delta) | [上涨方向](columns.md#directions-up) | [取舍与依据](columns.md#interpretation) | 针对的漏洞 |
|---|---|---:|---:|---:|---:|---:|---|---|
| 🟪 [TrackA 无污染硬先验](methods/TrackA-SoftVeto.md#hard-prior) | ② 潜空间锚定 | **0.728924** | 5.706045 | **0.094397** | **+0.011173** | 8/9 | GSE90063 达 +0.0146（胜数 19/72），但 GSE211862 暴跌 -0.0664（双库反向）。 | [减法失效](diagnostics/target-specificity.md)（静态先验） |
| 🟩 [N09 NoLN＋StepEMA](methods/N09.md) | ②＋⑥ | 0.727294 | 5.726088 | 0.095315 | +0.009540 | 8/9 | 2×2 消融最优；双库 Cosine↑、RMSE↓ 同步改善，唯一通过 6 背景 84 向泛化。 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md) |
| 🟩 [N09a 仅去扰动 LN](methods/N09a.md) | ② 扰动编码 | 0.722558 | 5.721081 | 0.095752 | +0.004804 | 5/9 | 单独移除 pert_encoder 两层 LN；双库 RMSE 大降，GSE211862 单用 Cosine 略降。 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md) |
| 🟪 [TrackA 无污染软否决](methods/TrackA-SoftVeto.md#soft-veto) | ② 潜空间锚定 | 0.721184 | 5.734713 | 0.096358 | +0.003434 | **9/9** | 冻结 Base＋STRING v12 无污染软否决；GSE90063 +0.0047，GSE211862 -0.0027。 | [减法失效](diagnostics/target-specificity.md)（静态先验） |
| ⬜ [原版 LA（Base_Sealed）](methods/Base.md) | ①–⑤ | 0.717754 | 5.744061 | 0.097151 | — | — | 共同封存基线；保留原双编码器（含两层 LN）、潜向量相加与原解码器。 | 原版基线 |
| 🟦 [Stage2_CondFlowRes](methods/Stage2-CondFlowRes.md) | ⑤ 条件残差流 | 0.717751 | 0.419923 | 0.097152 | +0.000000 | 6/9 | 冻结原均值，PCA 残差流恢复协方差与 W1，6/6 背景 var_r 与 cov Fro 胜 MeanCorr。 | [方差坍缩](diagnostics/within-batch-variance.md) |
| 🟧 [Base＋MeanCorr](methods/Stage2-CondFlowRes.md#meancorr) | ⑤ 零训练校正 | 0.717751 | 0.398033 | 0.097152 | +0.000000 | 4/9 | 零训练复用对照中心化残差并校均；MMD 降 93%，不改靶点方向。 | [方差坍缩](diagnostics/within-batch-variance.md)（零训练对照） |
| 🟧 [LA＋FMM（非负校均）](methods/LA-FMM.md#fmm-nonneg) | ⑤ 分布校正 | 0.717751 | 1.215287 | 0.097152 | +0.000000 | 4/9 | 单变量边际流匹配加非负校均；方差比仅 0.14–0.16，MMD 弱于 MeanCorr。 | [方差坍缩](diagnostics/within-batch-variance.md)（外部方法） |
| 🟩 [N06 StepEMA](methods/N06.md) | ⑥ 参数平均 | 0.716433 | 5.755973 | 0.097796 | -0.001320 | 5/9 | 同 fit.py 步级 EMA；GSE211862 Cosine↑ 显著，双库 RMSE 均微升。 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md)（优化稳定） |
| 🟪 [09 中心化 Sinkhorn](methods/09.md) | ⑥ OT 损失 | 0.713060 | 5.750003 | 0.098136 | -0.004694 | 2/9 | Phase 1 收官 4A；GSE211862 +0.0059，GSE90063 四项全退，方差比仍 4.2e-7。 | [方差坍缩](diagnostics/within-batch-variance.md)（Phase 1 收官） |
| 🟥 [M11e Decoder-Muon](methods/M11e.md) | ⑥ 优化器 | 0.711819 | 5.752083 | 0.098187 | -0.005934 | 3/9 | 旧 4 折初筛过线，全量 144 组双库均低于 Base（反例 FAIL_GATE）。 | [扰动LN缩放](diagnostics/pert-encoder-layernorm.md)（全量反例） |
| 🟥 [10 纯 Monge Gap*](methods/10.md) | ⑥ OT 损失 | 0.703306 | 4.988785 | 0.108944 | -0.014447 | 1/9 | Phase 1 收官 4B；固定 16 步 144/144 组边缘误差超限（门控未通过），双库 Cosine 均降。 | [方差坍缩](diagnostics/within-batch-variance.md)（门控未过） |
| 🟧 [LA＋FMM（原始）](methods/LA-FMM.md#fmm-raw) | ⑤ 分布校正 | 0.697597 | 1.215503 | 0.102545 | -0.020153 | 0/9 | 未做非负与均值回调；存在负表达条目且双库 Cosine/RMSE 退步。 | [方差坍缩](diagnostics/within-batch-variance.md)（外部方法） |
| 🟨 [Linear-Ridge（校均）](methods/Linear-Ridge.md) | 外部透明基线 | 0.659781 | **0.380334** | 0.102624 | -0.057970 | 0/9 | 可见条件岭回归线性可加基线＋校均；全基因 Cosine 弱于 LA，GSE90063 same_r 较高。 | [减法失效](diagnostics/target-specificity.md)（外部基线） |
| 🟨 [Ctrl-Only 对照](methods/Linear-Ridge.md#ctrl-only) | 外部下界 | -0.022293 | 0.513154 | 0.141693 | -0.751472 | 0/9 | 直接以同批训练对照作预测；Cosine 接近 0，用作零信号下界。 | 零扰动下界 |

[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [散点图索引](plots/README.md) · [损失曲线索引](byloss/plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

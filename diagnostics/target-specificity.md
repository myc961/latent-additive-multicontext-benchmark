# 漏洞二 · 减法失效与方向 C 零训练失败预警

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [散点图索引](../plots/README.md) · [损失曲线索引](../byloss/plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

**核心问题**：在单靶零测设定下，模型必须仅根据可见的 `Ctrl、B、C、AB、AC、BC、ABC` 推演隐藏单靶 `A`。当同组三个靶点高度共线或存在强上位交互时，即使整体 `Cosine logFC` 看起来较高，模型依然可能分不清隐藏的是哪个靶点（`same_r ≈ 0`、无法胜过三靶公共均值）。

## 一、方向 C：不训练模型、不接触测试集的零训练预警

我们仅利用训练阶段**可见条件**的基因表达均值，计算三个几何诊断量：
- **`D_sub`（可见减法分歧度）**：比较 `AB − B`、`AC − C`、`ABC − BC` 三条推演隐藏单靶路径之间的不一致程度；
- **`D_tri`（可见三元组分歧度）**：衡量三靶条件与两两可见条件叠加之间的残差偏离；
- **`R_BC`（可见单靶共线度）**：衡量可见单靶 `B` 与 `C` 表达变化向量的相关性。

| 评估集 | 指标 | Spearman ρ | 10,000 次置换 p | Top-25% 最差方向 AUROC ↑ | 结论 |
|---|---|---:|---:|---:|---|
| 主 24 方向（all24） | `D_sub` | +0.707 | 0.0005 | 0.750 | 显著预警 |
| 主 24 方向（all24） | `D_tri` | +0.742 | 0.0001 | 0.806 | 显著预警 |
| 主 24 方向（all24） | `R_BC` | +0.249 | 0.2418 | 0.407 | **单背景反向证伪** |
| 新 60 方向（all60） | `D_sub` | +0.719 | 0.0001 | **0.834** | **跨背景稳健复现** |
| 新 60 方向（all60） | `D_tri` | +0.519 | 0.0001 | 0.714 | 稳健复现 |
| 新 60 方向（all60） | `R_BC` | +0.500 | 0.0003 | 0.696 | 辛普森悖论（背景内全负） |

<a id="figures"></a>

## 结果图

[放大图](../plots/track_c_warning_84dirs.png)

![方向 C 零训练失败预警](../plots/track_c_warning_84dirs.png)

## 二、反例剖析：`BMDC LPS 3h` 上 Cosine 全胜与胜公共均值下跌

在 Stage 7 的 `GSE90063_BMDC_LPS_3h`（18 方向 × 3 种子 = 54 组）上，出现了一个极具启发性的解耦反例：
- `N09` 将该背景的 `Cosine logFC` 从 `0.465118` 提升至 `0.498730`（**+0.033612**，18/18 方向全胜，45/54 组胜出，Wilcoxon `p = 1.06e-7`），RMSE 也从 `Base` 下降 `-0.001716`；
- 但同一批预测的 **胜公共均值却从 `16/54` 下降至 `7/54`**，`same_r` 微降 `-0.003566`。

这一现象说明：在 LPS 急性免疫刺激背景中，各转录因子扰动共享庞大的炎症主轴，解除 LayerNorm 放大了公共炎症响应轴的拟合精度，却略微压缩了单靶特异残差的相对信噪比。

## 三、静态先验（Track A）与外部线性基线对照

- **Track A 无污染软否决**：在冻结 Base 上引入静态 STRING v12 先验，`Clean-HardPrior-ExtBio` 把 GSE90063 的胜公共均值从 9/72 提高到 19/72、Cosine 提高 +0.014609，但在 GSE211862 上暴跌 **-0.066434**；启用软否决后（`Clean-SoftVeto-ExtBio`）把 GSE211862 伤害止损到 -0.002659，但 GSE90063 收益也同步收敛至 +0.004665 且胜公共均值回到 9/72。详见 [Track A 方法页](../methods/TrackA-SoftVeto.md)。
- **外部线性基线**：`Linear-Ridge-Additive-MeanCorr` 在 GSE90063 的 `same_r`（`+0.0477`）高于原版 LA（`-0.0053`），但其全基因 Cosine（`0.6609`）落后原版 LA（`0.7135`）逾 5 个百分点，且胜公共均值仍为 `0/72`。详见 [Linear-Ridge 方法页](../methods/Linear-Ridge.md)。

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [散点图索引](../plots/README.md) · [损失曲线索引](../byloss/plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

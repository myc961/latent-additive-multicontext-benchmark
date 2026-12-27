# Track A · 静态 STRING v12 先验无污染软否决与事故对照

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md) · [结果图](#figures)

**② 潜空间锚定插值（无重训）**　在冻结的原版 Base 检查点上，利用外部静态 STRING v12 蛋白互作先验（`ExtBio`）或对照共表达（`CtrlCoExp`）为隐藏单靶构造潜空间锚点，并通过可见条件一致性门控（SoftVeto）决定是否否决不匹配的静态先验。绝不使用测试集构造先验。

<a id="figures"></a>

## 结果图

[放大图](../plots/method_TrackA_SoftVeto.png)

![Track A 双库逐方向 ΔCosine 对比、软否决止损与 Legacy 事故对照](../plots/method_TrackA_SoftVeto.png)

## 一、无污染潜空间锚定（Clean Latent Anchor，正式有效结果）

| 范围 | 方法（无污染潜空间锚定） | Cosine ↑ | ΔCos vs Base | MMD PCA ↓ | RMSE ↓ | same_r ↑ | 胜公共均值 |
|---|---|---:|---:|---:|---:|---:|---:|
| GSE90063 12向 | Base | 0.713499 | — | 5.754621 | 0.098212 | -0.005253 | 9/72 |
| GSE90063 12向 | Clean-HardPrior-ExtBio | 0.728108 | +0.014609 | 5.705197 | 0.094441 | -0.000907 | 19/72 |
| GSE90063 12向 | Clean-SoftVeto-ExtBio | 0.718164 | +0.004665 | 5.741207 | 0.097059 | -0.005937 | 9/72 |
| GSE90063 12向 | Clean-SoftVeto-ExtBio+MeanCorr | 0.718164 | +0.004665 | 0.396119 | 0.097059 | -0.005937 | 9/72 |
| GSE90063 12向 | Clean-SoftVeto-CtrlCoExp | 0.716234 | +0.002735 | 5.746500 | 0.097533 | -0.005345 | 9/72 |
| GSE90063 9向 | Base | 0.717751 | — | 5.744054 | 0.097152 | -0.022109 | 9/54 |
| GSE90063 9向 | Clean-HardPrior-ExtBio | 0.728924 | +0.011173 | 5.706045 | 0.094397 | -0.014295 | 17/54 |
| GSE90063 9向 | Clean-SoftVeto-ExtBio | 0.721184 | +0.003434 | 5.734713 | 0.096358 | -0.022589 | 9/54 |
| GSE90063 9向 | Clean-SoftVeto-ExtBio+MeanCorr | 0.721184 | +0.003434 | 0.392986 | 0.096358 | -0.022589 | 9/54 |
| GSE90063 9向 | Clean-SoftVeto-CtrlCoExp | 0.719522 | +0.001771 | 5.738958 | 0.096745 | -0.021958 | 9/54 |
| GSE211862 12向 | Base | 0.668908 | — | 6.560399 | 0.113509 | 0.880386 | 72/72 |
| GSE211862 12向 | Clean-HardPrior-ExtBio | 0.602474 | -0.066434 | 7.391993 | 0.168532 | 0.807815 | 72/72 |
| GSE211862 12向 | Clean-SoftVeto-ExtBio | 0.666249 | -0.002658 | 6.610131 | 0.116810 | 0.877784 | 72/72 |
| GSE211862 12向 | Clean-SoftVeto-ExtBio+MeanCorr | 0.666291 | -0.002616 | 0.542885 | 0.116810 | 0.877784 | 72/72 |
| GSE211862 12向 | Clean-SoftVeto-CtrlCoExp | 0.668908 | +0.000000 | 6.560399 | 0.113509 | 0.880386 | 72/72 |

- **双库相反的核心证据**：静态 STRING v12 硬先验在同通路高度共线的 `GSE90063`（NF-κB / STAT 免疫轴）上带来 `+0.014609` 增益并把胜公共均值从 9/72 提至 19/72；但在跨谱系分化转录因子 `GSE211862`（Ascl1/Myod1/Hnf1a/Pou5f1）上严重失配，暴跌 **`-0.066434`**。
- **软否决的止损效果与局限**：`Clean-SoftVeto-ExtBio` 成功拦截了 GSE211862 的大部分负迁移（将暴跌从 `-0.0664` 收敛至 `-0.0027`），但同时亦保守收窄了 GSE90063 的正向增益（`+0.0047`），无法实现双库双正突破。

## 二、早期事故对照（Legacy Full432：`alpha=0` 训练前后向失配）

早期重训版 Full432 存在 `alpha=0` 前后向梯度路径失配事故，已按官方 equal-batch 口径重评并单列存档，不混入有效方法对比：

| 范围 | 早期事故对照（legacy Full432 alpha=0 失配） | Cosine ↑ | ΔCos vs Base | RMSE ↓ | same_r ↑ | 胜公共均值 |
|---|---|---:|---:|---:|---:|---:|
| GSE90063 12向 | Legacy-HardPrior-ExtBio | 0.705526 | -0.007973 | 0.098365 | -0.017025 | 51/72 |
| GSE90063 12向 | Legacy-SoftVeto-ExtBio | 0.706012 | -0.007487 | 0.098255 | -0.016758 | 60/72 |
| GSE90063 12向 | Legacy-SoftVeto-CtrlCoExp | 0.697568 | -0.015931 | 0.100262 | 0.001976 | 58/72 |
| GSE211862 12向 | Legacy-HardPrior-ExtBio | 0.519019 | -0.149888 | 0.210011 | 0.637798 | 27/72 |
| GSE211862 12向 | Legacy-SoftVeto-ExtBio | 0.495116 | -0.173792 | 0.216852 | 0.601711 | 23/72 |
| GSE211862 12向 | Legacy-SoftVeto-CtrlCoExp | 0.599785 | -0.069122 | 0.161867 | 0.804471 | 25/72 |

逐组原始数据见 [data/track_a_groups.csv](../data/track_a_groups.csv)。

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md) · [结果图](#figures)

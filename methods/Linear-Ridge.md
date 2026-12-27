# 外部透明基线 · Linear-Ridge、Linear-DirectSub 与 Ctrl-Only

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md) · [结果图](#figures)

**独立透明基线**　仅使用训练可见条件（不依赖神经网络潜空间）拟合基因表达层面的线性加性模型，用于界定 LatentAdditive 相对透明线性方法的真实增益边界。所有超参（如岭回归 `ridge_alpha`）仅在可见验证集上选择。

## Linear-Ridge-Additive-MeanCorr（主两库三个范围）

| 范围 | 方向数 | Cosine ↑ | MMD PCA ↓ | RMSE ↓ | ΔCosine | 上涨方向 | same_r ↑ | 胜公共均值 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSE90063（P2–P4 9向） | 9 | 0.659781 | 0.380334 | 0.102624 | -0.057970 | 0/9 | 0.044340 | 0/54 |
| GSE90063（全部 12向） | 12 | 0.660883 | 0.374448 | 0.102221 | -0.052616 | 0/12 | 0.047736 | 0/72 |
| GSE211862（全部 12向） | 12 | 0.595588 | 0.628594 | 0.132683 | -0.073319 | 4/12 | 0.821080 | 72/72 |

<a id="ctrl-only"></a>

## Ctrl-Only 零扰动下界（主两库三个范围）

| 范围 | 方向数 | Cosine ↑ | MMD PCA ↓ | RMSE ↓ | ΔCosine | 上涨方向 | same_r ↑ | 胜公共均值 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSE90063（P2–P4 9向） | 9 | -0.022293 | 0.513154 | 0.141693 | -0.751472 | 0/9 | — | 0/54 |
| GSE90063（全部 12向） | 12 | -0.020895 | 0.503848 | 0.140805 | -0.752757 | 0/12 | — | 0/72 |
| GSE211862（全部 12向） | 12 | 0.055909 | 2.027640 | 0.228262 | -0.612998 | 1/12 | — | 0/72 |

## 核心发现与边界

- **神经网络主干的净价值**：在主两库及 4 个全新背景（共 6 背景）上，原版 LA 的全基因 `Cosine logFC` **6/6 背景全部高于 `Linear-Ridge-Additive-MeanCorr`**（如 GSE90063 `0.7135 vs 0.6609`，GSE211862 `0.6691 vs 0.5956`，BMDC 3h `0.4715 vs 0.3124`），而直接减法 `Linear-DirectSub` 在 GSE90063 上甚至崩塌至 `-0.0208`。
- **线性基线的局部优势（诚实披露）**：在 `GSE211862_24h`（RMSE `0.1163 vs 0.1224`）与 `GSE211862_72h`（RMSE `0.1248 vs 0.1424`，`same_r` `0.6789 vs 0.5890`，胜公共均值 `36/36 vs 31/36`）上，`Linear-Ridge-Additive-MeanCorr` 在幅度与单靶相对对比上表现出很强的竞争力；在 GSE90063 主库上其 `same_r`（`+0.0477`）亦高于原版 LA（`-0.0053`），但全基因方向显著落后且胜公共均值仍为 `0/72`。

<a id="figures"></a>

## 结果图

[放大图](../plots/method_Linear_Ridge.png)

![外部透明基线 Linear-Ridge 与 Ctrl-Only 六背景对比](../plots/method_Linear_Ridge.png)

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md) · [结果图](#figures)

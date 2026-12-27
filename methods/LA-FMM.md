# LA＋FMM（Raw / NonNeg_MeanCorr）· 单变量边际流匹配对照

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md) · [结果图](#figures)

**⑤ 分布校正**　在冻结原版 LA 预测均值上，基于训练可见条件的逐条件中心化残差拟合单变量边际流匹配（Flow Matching Marginals），分别评测原始输出 `FMM_Raw` 与叠加非负截断＋均值回调的 `FMM_NonNeg_MeanCorr`。

## 主两库三个范围实测（FMM_NonNeg_MeanCorr）

| 范围 | 方向数 | Cosine ↑ | MMD PCA ↓ | RMSE ↓ | ΔCosine | 上涨方向 | same_r ↑ | 胜公共均值 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSE90063（P2–P4 9向） | 9 | 0.717751 | 1.215287 | 0.097152 | +0.000000 | 4/9 | -0.022108 | 9/54 |
| GSE90063（全部 12向） | 12 | 0.713499 | 1.230627 | 0.098212 | +0.000000 | 6/12 | -0.005253 | 9/72 |
| GSE211862（全部 12向） | 12 | 0.669054 | 1.528889 | 0.113508 | +0.000147 | 6/12 | 0.880388 | 72/72 |

## 主两库三个范围实测（FMM_Raw）

| 范围 | 方向数 | Cosine ↑ | MMD PCA ↓ | RMSE ↓ | ΔCosine | 上涨方向 | same_r ↑ | 胜公共均值 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSE90063（P2–P4 9向） | 9 | 0.697597 | 1.215503 | 0.102545 | -0.020153 | 0/9 | -0.022108 | 6/54 |
| GSE90063（全部 12向） | 12 | 0.693749 | 1.227463 | 0.103608 | -0.019750 | 0/12 | -0.005253 | 6/72 |
| GSE211862（全部 12向） | 12 | 0.652673 | 1.459214 | 0.115602 | -0.016234 | 2/12 | 0.880387 | 72/72 |

## 核心发现

- **原始版 `FMM_Raw` 会破坏均值与合法性**：在 GSE90063 和 GSE211862 分别引入 19,126 与 5,677 处负表达条目，导致 Cosine 分别下降 `-0.019750` 与 `-0.016234`。
- **加非负校均后仍严重欠离散**：`FMM_NonNeg_MeanCorr` 在 6 个背景的批内方差比仅 `0.14–0.37`（`FMM_Raw` 为 `0.15–0.40`，均远低于真实离散度 1.0），`MMD PCA` 和 `logvar MAE` 均大幅落后于零训练 `MeanCorr` 与 `Stage2_CondFlowRes`（详见 [六背景全景页](../contexts6.md#dist)）。

<a id="figures"></a>

## 结果图

[放大图](../plots/method_LA_FMM.png)

![LA+FMM 六背景方差比坍缩、LogVar MAE 与 MMD 对比](../plots/method_LA_FMM.png)

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md) · [结果图](#figures)

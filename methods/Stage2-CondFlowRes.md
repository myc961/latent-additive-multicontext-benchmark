# Stage2_CondFlowRes 与 Base＋MeanCorr · 单细胞条件残差流

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md) · [结果图](#figures)

**⑤ 条件残差流（冻结原均值）**　针对[漏洞三 · 批内方差坍缩](../diagnostics/within-batch-variance.md)，完全冻结原版 LatentAdditive 的均值预测，在训练可见条件残差的冻结 PCA 坐标上训练条件残差流（CondFlow），生成扰动条件相关的单细胞残差并执行非负截断与逐基因精确均值回调。评测阶段全程使用各组检查点冻结的 `pca_components` 与 `pca_mean`，绝不在测试集上重拟合 PCA。

<a id="meancorr"></a>

## 与零训练 Base＋MeanCorr 的严格对照

`Base＋MeanCorr` 直接复用同批训练对照细胞的中心化残差（零训练、不含扰动条件信息），叠加相同的非负截断与均值回调。二者在全部 6 个背景上保持完全一致的 Cosine logFC 与 RMSE，因此**高阶分布指标（`var_r`、`cov Fro`、`Top-50 W1`）的差值即代表条件残差流相对对照残差复用的纯粹净贡献**。

### 主两库三个范围实测（Stage2_CondFlowRes）

| 范围 | 方向数 | Cosine ↑ | MMD PCA ↓ | RMSE ↓ | ΔCosine | 上涨方向 | same_r ↑ | 胜公共均值 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSE90063（P2–P4 9向） | 9 | 0.717751 | 0.419923 | 0.097152 | +0.000000 | 6/9 | -0.022108 | 9/54 |
| GSE90063（全部 12向） | 12 | 0.713499 | 0.425464 | 0.098212 | +0.000000 | 8/12 | -0.005253 | 9/72 |
| GSE211862（全部 12向） | 12 | 0.669054 | 0.535908 | 0.113508 | +0.000147 | 9/12 | 0.880388 | 72/72 |

### 主两库高阶分布指标对比（Stage2_CondFlowRes vs MeanCorr vs Base）

| 范围 | 方法 | MMD PCA ↓ | var_ratio | var_r ↑ | logvar MAE ↓ | cov Fro ↓ | Top-50 W1 ↓ |
|---|---|---:|---:|---:|---:|---:|---:|
| GSE90063 12向 | Base | 5.7546 | 3.91e-07 | 0.2860 | 12.9860 | 12.7564 | 0.8134 |
| GSE90063 12向 | MeanCorr | 0.4036 | 0.8506 | 0.8117 | 0.2761 | 8.4947 | **0.2036** |
| GSE90063 12向 | **Stage2_CondFlowRes** | 0.4255 | 0.8161 | **0.8193** | 0.2920 | **8.4632** | 0.2050 |
| GSE211862 12向 | Base | 6.5604 | 8.84e-08 | 0.3465 | 13.2295 | 18.2274 | 0.9034 |
| GSE211862 12向 | MeanCorr | 0.5110 | 0.9383 | 0.6911 | 0.2441 | 15.3314 | 0.4800 |
| GSE211862 12向 | **Stage2_CondFlowRes** | 0.5359 | 0.8799 | **0.7174** | 0.2505 | **14.0169** | **0.4314** |

<a id="figures"></a>

## 结果图

### 六背景高阶单细胞分布净收益（vs MeanCorr 与 Base）

[放大图](../plots/method_Stage2_CondFlowRes.png)

![Stage2_CondFlowRes 六背景高阶单细胞分布净收益](../plots/method_Stage2_CondFlowRes.png)

### 六背景四法分布指标全景对照

[放大图](../plots/contexts6_condflow_dist.png)

![六背景单细胞分布保真对比](../plots/contexts6_condflow_dist.png)

6 背景完整数值表请见 [六背景全景页](../contexts6.md#dist)。

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md) · [结果图](#figures)

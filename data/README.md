# 数据字典与一键复算说明

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

本目录包含驱动全仓库表格与 16 张高清结果图（见 [结果图索引](../plots/README.md)；其中 09/10 训练验证曲线取自对应 Phase 1 收官逐轮原始日志）的全部机器可读 CSV 原值。所有文件均经 UTF-8 编码、纯 ASCII 路径命名及 `safetext` 隐私零泄漏扫描，单文件体积均小于 500 KB。

## 文件清单（共 13 个 CSV）

| 文件名 | 行数 | 列数 | 内容说明 |
|---|---:|---:|---|
| [main24_v12_geometry.csv](main24_v12_geometry.csv) | 576 | 8 | 主 24 方向 × 6 种子 Stage 6 修正 `z['target']` 潜空间几何诊断（4 臂 × 144 组 = 576 行，含 ratio3:1、ratio2:1、add_err）。 |
| [main24_v12_groups.csv](main24_v12_groups.csv) | 720 | 12 | 主 24 方向 × 6 种子 v12 完整 2×2 消融四臂（Base_Sealed、N06、N09a、N09）与 Stage 3 全量反例 M11e 逐组配对原值（5 臂 × 144 组 = 720 行）。 |
| [main24_v8_all10_groups.csv](main24_v8_all10_groups.csv) | 1440 | 17 | 主 24 方向 × 6 种子 v8 Stage 1 纯 CPU 10 法同口径逐组原值（10 法 × 144 组 = 1,440 行，含 var_r、logvar_mae、top50_cov_fro、top50_w1、pca100_energy）。 |
| [phase1_09_10_groups.csv](phase1_09_10_groups.csv) | 432 | 15 | Phase 1 收官两项（Batch 4A `09_CenteredSinkhorn` 与 Batch 4B `10_PureMongeGap`）及同配对 `Base` 逐组原值（3 臂 × 144 组 = 432 行，含 `gate_status` 标记）。 |
| [ranking_summary.csv](ranking_summary.csv) | 129 | 18 | 由上述全部逐组 CSV 自动汇总的三主范围与六背景总表（129 行），供 `verify.py` 逐单元格复算校验（最大容差 < 1e-6）。 |
| [screening_funnel.csv](screening_funnel.csv) | 27 | 17 | v12 Batch 1–7 全部 27 项小规模门控初筛汇总（严格标明旧 4 折×2 种子与硬 8 折×3 种子协议及 `N10` 漏清梯度事故）。 |
| [stage7_n09_directions.csv](stage7_n09_directions.csv) | 120 | 11 | Stage 7（Eval_v2_fixed）4 个全新背景 60 方向逐方向汇总原值（120 行）。 |
| [stage7_n09_geometry.csv](stage7_n09_geometry.csv) | 360 | 8 | Stage 7（Eval_v2_fixed）4 个全新背景 360 组潜空间几何原值。 |
| [stage7_n09_groups.csv](stage7_n09_groups.csv) | 360 | 16 | Stage 7（Eval_v2_fixed）4 个全新独立背景 × 60 方向 × 3 对齐种子 `[314, 2718, 51735]` N09 vs Base 逐组原值（360 行）。 |
| [track_a_groups.csv](track_a_groups.csv) | 1440 | 15 | v7 Track A 1,440 组配对原值，通过 `method` 后缀严格区分 `clean_latent_anchor` 无污染正式结果与 `legacy_Full432_alpha0_training_mismatch` 事故对照。 |
| [track_c_84dirs_raw.csv](track_c_84dirs_raw.csv) | 84 | 12 | 6 背景全部 84 个方向的零训练可见几何诊断（R_BC、D_sub、D_tri）与 Base 方向均值（84 行，不含任何本地路径）。 |
| [track_c_diagnostics.csv](track_c_diagnostics.csv) | 108 | 14 | 方向 C 零训练预警方向级统计总表（合并主 24 向与新 60 向各子范围 Spearman/Kendall、10,000 次置换 p、AUROC 与 Bootstrap 95% CI，108 行）。 |
| [v8_stage3_7arms_groups.csv](v8_stage3_7arms_groups.csv) | 1260 | 22 | v8 Stage 3（Eval_v2_fixed）4 个全新背景 × 60 方向 × 3 种子 `[42, 314, 2718]` 7 臂分布保真与外部基线逐组原值（1,260 行）。 |

## 一键本地复算与完整性校验

在仓库根目录运行 Python 3 校验脚本（依赖 `pandas`、`numpy`、`Pillow`）：

```bash
python verify.py
```

`verify.py` 将自动执行 5 项强制检查：
1. 核验全部 13 个 CSV 完整可读且无意外缺失；
2. 从逐组 CSV 重新计算 `ranking_summary.csv` 中全部 129 行汇总指标，校验最大绝对误差 `< 1e-6`；
3. 从 `ranking_summary.csv` 核对 `README.md`、`gse211862.md`、`small9.md`、`contexts6.md` 关键主表数值一致；
4. 检查全部 Markdown 内部相对链接与图片引用 100% 存在、无断链，并强制断言全部 11 篇 `methods/*.md`、3 篇 `diagnostics/*.md`、`contexts6.md`、`screening.md` 与 `plots/README.md` 均包含有效内嵌结果图；
5. 对全部文本文件执行 `safetext` 隐私零泄漏正则扫描，并对 `plots/*.png` 执行无元数据与 `PIL.Image.verify()` 图像完整性校验。

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [结果图索引](../plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

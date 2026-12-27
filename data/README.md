# 数据字典、可复现生成脚本与一键校验说明

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [散点图索引](../plots/README.md) · [损失曲线索引](../byloss/plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

本目录包含驱动全仓库 **35 篇方法详情页**、**40 张配对散点/总览图**（[散点图索引](../plots/README.md)）与 **43 张真实训练曲线/诊断图**（[损失曲线索引](../byloss/plots/README.md)）的全部机器可读 CSV 原值；逐轮训练日志压缩归档位于 `byloss/data/`（含主库 `GSE90063_curves.zip`、`GSE211862_curves.zip` 与初筛 `screening_v12_curves.zip`）。

## 一、CSV 文件清单（共 15 个）

| 文件名 | 行数 | 列数 | 内容说明 |
|---|---:|---:|---|
| [main24_v12_geometry.csv](main24_v12_geometry.csv) | 576 | 8 | 主 24 方向 × 6 种子 Stage 6 修正 `z['target']` 潜空间几何诊断（576 行）。 |
| [main24_v12_groups.csv](main24_v12_groups.csv) | 720 | 12 | 主 24 方向 × 6 种子 v12 2×2 消融四臂（Base_Sealed、N06、N09a、N09）与 Stage 3 反例 M11e 逐组原值（720 行）。 |
| [main24_v8_all10_groups.csv](main24_v8_all10_groups.csv) | 1440 | 17 | 主 24 方向 × 6 种子 v8 Stage 1 纯 CPU 10 法同口径逐组原值（1,440 行）。 |
| [method_audit_summary.csv](method_audit_summary.csv) | 35 | 8 | 全仓库 35 项方法工程审计台账（`audit_denied_count`、`switch=0` 差值、`vc/vb`、显存峰值等，35 行）。 |
| [phase1_09_10_groups.csv](phase1_09_10_groups.csv) | 432 | 15 | Phase 1 收官两项（09 / 10）及同配对 Base 逐组原值（432 行）。 |
| [ranking_summary.csv](ranking_summary.csv) | 129 | 18 | 全部逐组 CSV 自动汇总的三主范围与六背景总表（129 行），供 `verify.py` 复算校验。 |
| [screening_funnel.csv](screening_funnel.csv) | 27 | 17 | v12 Batch 1–7 全部 27 项初筛汇总（27 行）。 |
| [screening_v12_groups.csv](screening_v12_groups.csv) | 560 | 19 | v12 Batch 1–7 全部候选及参照臂逐折×逐种子真实落盘明细（560 行），驱动全部 24 篇初筛详情页与散点图。 |
| [stage7_n09_directions.csv](stage7_n09_directions.csv) | 120 | 11 | Stage 7 四新背景 60 方向逐方向汇总（120 行）。 |
| [stage7_n09_geometry.csv](stage7_n09_geometry.csv) | 360 | 8 | Stage 7 四新背景 360 组潜空间几何原值。 |
| [stage7_n09_groups.csv](stage7_n09_groups.csv) | 360 | 16 | Stage 7 四新背景 60 向 × 3 对齐种子 N09 vs Base 逐组原值（360 行）。 |
| [track_a_groups.csv](track_a_groups.csv) | 1440 | 15 | v7 Track A 1,440 组配对原值（区分 Clean 正式版与 Legacy 事故对照）。 |
| [track_c_84dirs_raw.csv](track_c_84dirs_raw.csv) | 84 | 12 | 6 背景全部 84 方向可见几何诊断与 Base 方向均值（84 行）。 |
| [track_c_diagnostics.csv](track_c_diagnostics.csv) | 108 | 14 | 方向 C 零训练预警方向级统计总表（108 行）。 |
| [v8_stage3_7arms_groups.csv](v8_stage3_7arms_groups.csv) | 1260 | 22 | v8 Stage 3 四新背景 60 向 × 3 种子 7 臂分布保真与外部基线逐组原值（1,260 行）。 |

## 二、可复现图表与页面生成脚本

仓库内固化了完整只读生成脚本 [scripts/build_method_pages_and_plots.py](../scripts/build_method_pages_and_plots.py)：

```bash
# 直接基于仓库内 CSV 与曲线归档一键重生成全部 35 篇方法页与图表：
python scripts/build_method_pages_and_plots.py

# 或指定原始实验根目录（严格只读）重新提取并重建全部图表与页面：
python scripts/build_method_pages_and_plots.py --source-root "<SOURCE_EXPERIMENT_ROOT>"
```

## 三、一键完整性、链接锚点、图像与复算校验

```bash
python verify.py
```

`verify.py` 自动执行 5 项硬核验：
1. 核验全部文件 ASCII 路径、体积 `< 5 MB`、全文本与压缩包内 CSV 隐私零泄漏（`safetext`）、全部 PNG 无元数据且通过 `PIL.Image.verify()`；
2. 核验全部 Markdown 相对链接 **与 `#anchor` 锚点 100% 有效、0 死链**；
3. 强制断言全部 **35/35** `methods/*.md` 均包含 5 大完整板块（方法介绍、完整结果表、反例与审计、配对散点图、真实训练/验证曲线或零训练声明诊断图）；
4. 核验 `plots/` 全部 40 张 PNG 100% 索引于 `plots/README.md`，`byloss/plots/` 全部 43 张 PNG 100% 索引于 `byloss/plots/README.md`；
5. 从逐组 CSV 重新计算 `ranking_summary.csv` 与 `screening_funnel.csv`，校验最大绝对误差 `< 1e-6`。

[首页（GSE90063 12方向）](../README.md#ranking) · [GSE211862 12方向](../gse211862.md#ranking) · [历史9方向](../small9.md#ranking) · [六背景84方向](../contexts6.md#contexts) · [初筛漏斗](../screening.md) · [散点图索引](../plots/README.md) · [损失曲线索引](../byloss/plots/README.md) · [方法与出处](../sources.md) · [指标定义](../columns.md) · [数据与复算](../data/README.md)

- [HardPrior-Trainable groups](hardprior_groups.csv) · [summary](hardprior_summary.json) · [loss history](hardprior_train_history.csv)

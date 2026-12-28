# HardPrior-Trainable-Reconstruction

[返回首页](../README.md) · [Clean-HardPrior 原页](TrackA-SoftVeto.md#hard-prior) · [方法与出处](../sources.md) · [数据与复算](../data/README.md)

> 这是独立的可训练重构实验。原 `Clean-HardPrior-ExtBio` 页面与图片保留为静态对照，本页不覆盖、不混算原结果。

## 一、方法介绍

## 方法介绍

该方法使用冻结 STRING v12 先验作为训练可见条件的正则项，更新原版 LatentAdditive Base 的全部参数。没有新增网络模块。训练主损失为原版可见条件重建 MSE，另加 `5.0 × 0.5 × prior_loss`。训练、验证和早停只使用可见 train/val 条件。隐藏靶点、test、pool、other_test 不参与先验、门控、选轮或指标计算。

公开 Clean-HardPrior 没有提供足以逐位重现其内部 forward、alpha 和逐折门控的完整源码，因此本实验明确命名为 `Reconstruction`，不声称与原实现逐位相同。

### 训练口径

- 8 个冻结方向，3 个种子 `[314, 2718, 51735]`，共 24 个 GPU 训练组。
- `max_epochs=500`，`patience=50`，Adam `lr=3e-4`，`weight_decay=1e-8`。
- 训练记录：[`data/hardprior_train_history.csv`](../data/hardprior_train_history.csv)。
- CPU 官方评测：72 行，Base、同折 Clean-HardPrior、HardPrior-Trainable 三臂。

## 二、完整实测结果表

## 同折官方结果

| 数据集 | Base Cosine | Clean Cosine | Trainable Cosine | ΔCos vs Base | Base RMSE | Clean RMSE | Trainable RMSE | ΔRMSE vs Base | Base MMD | Clean MMD | Trainable MMD | Trainable same_r | Clean win_public | Trainable win_public |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GSE90063 | 0.641767 | 0.664934 | 0.634326 | -0.007441 | 0.117027 | 0.110857 | 0.116750 | -0.000278 | 5.034941 | 5.999553 | 5.992492 | 0.602361 | 12 | 12 |
| GSE211862 | 0.579151 | 0.499312 | 0.414833 | -0.164318 | 0.111801 | 0.135260 | 0.166951 | +0.055151 | 4.834204 | 6.592966 | 6.958208 | 0.415788 | 9 | 5 |

### 逐方向反例

- GSE90063 同折结果中 Trainable 的平均 ΔCos 为 `-0.007441`，7/12 组胜出。
- GSE211862 同折结果中 Trainable 的平均 ΔCos 为 `-0.164318`，12/12 组低于 Base，RMSE `+0.055151`。该失败被完整保留。
- Clean-HardPrior 同折控制也在 GSE211862 下降 `-0.079840`。这与历史 24 方向汇总中的静态 Clean 结果不同，原因是本页只报告相同 8 折×3种子配对口径，不能把不同样本口径混在一起。

## 历史 Clean-HardPrior 结果（单独封存）

历史 GitHub 页面保留的原始全量汇总是 GSE90063 `ΔCos +0.014609`、GSE211862 `ΔCos -0.066434`。它不是本次 8 折重评结果。

## 四、配对散点图

<a id="figures"></a>## 配对散点图

![HardPrior paired scatter](../plots/scatter_HardPrior_Trainable_Reconstruction.png)

## 五、

<a id="curves"></a>## 真实训练与验证损失

[配对散点图](#figures)

![HardPrior train validation loss](../byloss/plots/hardprior_trainable_loss.png)

曲线来自 24 个训练组的 `history.json`，图中绘制每轮跨组中位数。Clean-HardPrior 没有重训，因此继续保留原页的零训练诊断图，不把它改写成训练曲线。

## 三、反例与审计状态

## 审计状态

| 检查项 | 结果 |
|---|---|
| GPU 训练组 | 24/24 |
| CPU 评测行 | 72/72 |
| audit denied | 0 |
| train/val 靶点泄漏 | 0，硬断言通过 |
| CUDA 峰值 | 55,221,760 bytes |
| debugpy | 未安装，记录为 false，未伪造为 true |
| GPU 锁 | 训练结束释放 |
| 结果真实性 | 失败结果与最差方向保留，未删行 |

## 证据文件

- [`data/hardprior_groups.csv`](../data/hardprior_groups.csv)
- [`data/hardprior_summary.json`](../data/hardprior_summary.json)
- [`data/gate_audit.json`](../data/gate_audit.json)
- [`scripts/run_hardprior_trainable_gpu.py`](../scripts/run_hardprior_trainable_gpu.py)
- [`scripts/run_hardprior_eval_cpu.py`](../scripts/run_hardprior_eval_cpu.py)
[训练/验证曲线](#curves)
## 文献与项目适配边界（2026-12-28）

**原始出处** Damian Szklarczyk、Rebecca Kirsch、Mikaela Koutrouli 等（STRING 团队，EMBL、苏黎世大学、哥本哈根大学，2023）发布 STRING 12 蛋白关联网络，用于整合蛋白互作与功能关联证据。

**与本页对应** 训练正则使用冻结 STRING v12 先验作为可见条件的外部网络信息。

**项目边界** `HardPrior-Trainable-Reconstruction` 的损失系数、训练重构流程和同折评测是项目自定义，未找到与本页逐位相同的独立论文或官方实现。公开 Clean-HardPrior 不足以支持逐位复现，页面已有这一限制和失败反例。

**可核验链接** [STRING 2023 DOI 10.1093/nar/gkac1000](https://doi.org/10.1093/nar/gkac1000) · [STRING 官方站点](https://string-db.org/) · [STRING 研究引用页](https://trust.string-db.org/cgi/access?footer_active_subpage=archive)

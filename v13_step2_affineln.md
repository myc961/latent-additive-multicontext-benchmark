# v13 Step2 AffineLN mechanism

Affine LayerNorm, NoLN, StepEMA and Batch8 screening are reported separately.

[Groups](data/v13/step2_groups.csv), [directions](data/v13/step2_directions.csv), [geometry](data/v13/step2_geometry.csv).

![Geometry](plots/v13_step2_affineln_geometry.png)

![Paired scatter](plots/v13_step2_affineln_scatter.png)

## 方法出处与项目适配边界

- Layer Normalization：Jimmy Lei Ba、Jamie Ryan Kiros、Geoffrey E. Hinton（2016），提出逐样本层归一化与可学习增益/偏置，见 [arXiv:1607.06450](https://arxiv.org/abs/1607.06450) 与 [DOI 10.48550/arXiv.1607.06450](https://doi.org/10.48550/arXiv.1607.06450)。本页的 NoLN、AffineLN 和原点审计是本项目在 LatentAdditive 主干中的适配与消融，不声称该论文提出这些臂。
- Norman19 数据与双扰动设计：Thomas M. Norman 等（2019），Science 365:786–793，DOI [10.1126/science.aax4438](https://doi.org/10.1126/science.aax4438)。该工作提供 Perturb-seq 遗传互作测量背景，本项目只引用数据任务边界，不把本项目指标归因于原论文。

项目适配边界：本页的 C_AffineLN_StepEMA、N13–N16、ratio_pre/post 与 additivity_ABC 是仓库内的实验臂和审计字段，未找到独立正式论文。所有结论以 data/v13/step2_groups.csv 与 step2_geometry.csv 为准。

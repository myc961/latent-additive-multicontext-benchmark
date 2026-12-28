# v13 Step5 Norman19

Independent Norman19 forward-combination and reverse-single tasks.

[Groups](data/v13/step5_groups.csv), [condition means](data/v13/step5_condition_means.csv), [geometry](data/v13/step5_geometry.csv), [pairwise tests](data/v13/step5_pairwise_tests.json), and [verified split](data/v13/norman19_actual_splits_verified.json).

![Norman19 summary](plots/v13_step5_norman19.png)

![Paired scatter](plots/v13_step5_norman19_scatter.png)

## 方法出处与项目适配边界

- Norman19 原始 Perturb-seq 互作实验：Thomas M. Norman 等（2019），Science 365:786–793，DOI [10.1126/science.aax4438](https://doi.org/10.1126/science.aax4438)。本页沿用该数据任务的前向组合/反向单靶边界，评价表与 split JSON 仍以本仓库文件为唯一口径。
- Compositional Perturbation Autoencoder：Mohammad Lotfollahi 等（2023），Molecular Systems Biology 19:e11517，DOI [10.15252/msb.202211517](https://doi.org/10.15252/msb.202211517)。CPA 说明复杂扰动的组合建模功能，本页的 Base_LA、C_AffineLN、N09a、N09 是本项目对照臂，不是 CPA 的复现声明。
- scGPT：Bowen Cui 等（2024），Nature Methods 21:1470–1480，DOI [10.1038/s41592-024-02201-0](https://doi.org/10.1038/s41592-024-02201-0)，官方代码 [bowang-lab/scGPT](https://github.com/bowang-lab/scGPT)。该工作是单细胞生成式预训练与扰动响应预测的外部背景，未被当作 Norman19 本页结果来源。

项目适配边界：80/20 拆分、HVG 一致性、504/504 非负投影、n_perts=105 几何表和所有数值均来自 data/v13/step5_*。仓库未发现 Step5_Norman19/runs/trace.json，因此只保留现有汇总图与散点图，不生成伪造训练曲线。

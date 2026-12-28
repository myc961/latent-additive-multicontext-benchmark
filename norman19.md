# Norman19：N09 NoLN＋StepEMA 结果与 DECO 对照边界

Norman19 是独立于 GSE90063 与 GSE211862 的 Perturb-seq 数据集。本页只汇报仓库已保存的 Step5 数据和结果，不训练、不评估原始实验目录，也不把其他数据集的结论外推到 Norman19。

## 数据、拆分与可复核文件

- **Forward_Combo** 使用 `data/v13/norman19_actual_splits_verified.json` 中的 27 个未见双扰动测试条件。`step5_groups.csv` 对每个方法记录 81 行，即 27 个条件 × 3 个种子。
- **Reverse_Single** 使用同一 JSON 中的 15 个未见单靶测试条件。`step5_groups.csv` 对每个方法记录 45 行，即 15 个条件 × 3 个种子。
- 可直接回读 [方法分组结果](data/v13/step5_groups.csv)、[条件均值](data/v13/step5_condition_means.csv)、[几何审计](data/v13/step5_geometry.csv)、[配对检验](data/v13/step5_pairwise_tests.json) 和 [已核验拆分](data/v13/norman19_actual_splits_verified.json)。结果图仍保留为 [Norman19 汇总图](plots/v13_step5_norman19.png) 与 [配对散点图](plots/v13_step5_norman19_scatter.png)。

## N09 与原版 LatentAdditive 的 Norman19 结果

N09 去除 `pert_encoder` 的 LayerNorm，并加入 StepEMA。`Base_LA_Official` 是仓库中的原版 LatentAdditive，保留两路编码器、潜在特征相加和原解码器，可作为“普通 add”对照。仓库没有另一个独立命名为 `ordinary_add` 的 Norman19 结果，所以不把其他方法的输出改名为普通 add。`N09a_NoLN_Only` 作为去除 LayerNorm、未加入 StepEMA 的消融行一并列出。

下表是 `step5_groups.csv` 的逐行算术均值，行数保留种子重复。Cosine logFC、same_r、胜公共均值越高越好，RMSE 与 MMD PCA 的方向按仓库指标定义解释。表格只做同一 CSV 口径的并列记录，不能据此宣称一个方法在所有生物学问题上总体优越。

| 任务 | 方法 | 行数 | Cosine logFC | RMSE | MMD PCA | same_r | 胜公共均值 |
|---|---|---:|---:|---:|---:|---:|---:|
| Forward_Combo | `Base_LA_Official` | 81 | 0.809679 | 0.064207 | 8.663626 | 0.863423 | 0.975309 |
| Forward_Combo | `N09a_NoLN_Only` | 81 | 0.793237 | 0.068781 | 8.768424 | 0.825005 | 0.938272 |
| Forward_Combo | `N09_NoLN_StepEMA` | 81 | 0.823045 | 0.065673 | 8.763905 | 0.841330 | 0.938272 |
| Reverse_Single | `Base_LA_Official` | 45 | 0.736854 | 0.062247 | 7.271093 | 0.797998 | 0.911111 |
| Reverse_Single | `N09a_NoLN_Only` | 45 | 0.775699 | 0.057855 | 7.189748 | 0.815654 | 0.977778 |
| Reverse_Single | `N09_NoLN_StepEMA` | 45 | 0.806517 | 0.057627 | 7.230599 | 0.821651 | 1.000000 |

全部逐条件差值和反例见 [step5_pairwise_tests.json](data/v13/step5_pairwise_tests.json)，不要用表中的单个均值替代这些配对结果。`flow_status`、非负投影计数和几何量也保留在原始 CSV/JSON 中，未在此页重算或改写。

## DECO 的出处、对照数据和指标

- 论文中的 **DECO** 全名是 *De-correlating expression in gene-set analysis*，作者 Dougu Nam，*Bioinformatics* 26(18):i511–i516（2010），DOI [10.1093/bioinformatics/btq380](https://doi.org/10.1093/bioinformatics/btq380)。可核对 [Oxford 原文](https://academic.oup.com/bioinformatics/article/26/18/i511/205888) 与 [PMC 全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC2935420/)。论文说明 DECO 通过基因集表达相关结构的去相关来校正 GSA 偏差，并给出程序地址 `ftp://deco.nims.re.kr/pub`。
- DECO 论文的对照数据是模拟及真实基因表达的**基因集分析**，报告经验 P 值、灵敏度和特异度等 GSA 指标。它不是本仓库的细胞级扰动响应预测器，论文没有使用 Norman19 固定拆分，也没有本页的 Cosine logFC、RMSE、MMD PCA、same_r、var_r、cov Fro 或 Top-50 W1 指标。

| 方法 | Norman19 同一拆分输出 | 共同指标 | 当前证据 |
|---|---|---|---|
| `Base_LA_Official`（原版 LatentAdditive/普通 add 对照） | 有 | Cosine logFC、RMSE、MMD PCA、same_r 等 | `step5_groups.csv` 与配对 JSON |
| `N09_NoLN_StepEMA` | 有 | 同上 | `step5_groups.csv` 与配对 JSON |
| DECO（论文方法） | 没有 | 没有与上述指标对齐的 Norman19 输出 | 仅有 GSA 论文与其程序地址 |

仓库的 `step5_groups.csv`、`step5_condition_means.csv`、`step5_pairwise_tests.json` 以及历史报告均没有 DECO 方法行、Norman19 DECO 预测值或同一测试条件上的官方实现输出。因此当前页面明确保留比较缺口，**不声称 N09 或普通 add 优于或劣于 DECO，也不填入 DECO 数字**。只有取得同一 Norman19 拆分、同一预测输出并预先锁定共同指标后，才可以做跨方法比较。

## 方法出处与项目适配边界

- Norman19 原始 Perturb-seq 互作实验：Thomas M. Norman 等（2019），*Science* 365:786–793，DOI [10.1126/science.aax4438](https://doi.org/10.1126/science.aax4438)。本页沿用该数据的前向组合与反向单靶边界，评估表以拆分 JSON 作为唯一入口。
- Compositional Perturbation Autoencoder：Mohammad Lotfollahi 等（2023），*Molecular Systems Biology* 19:e11517，DOI [10.15252/msb.202211517](https://doi.org/10.15252/msb.202211517)。CPA 说明复杂扰动的组合建模能力，本页的 `Base_LA_Official`、`C_AffineLN`、`N09a`、`N09` 是本项目对照臂，不是 CPA 复现声明。
- scGPT：Bowen Cui 等（2024），*Nature Methods* 21:1470–1480，DOI [10.1038/s41592-024-02201-0](https://doi.org/10.1038/s41592-024-02201-0)，[官方代码](https://github.com/bowang-lab/scGPT)。该工作是单细胞生成式预训练与扰动响应预测的外部背景，未被当作本页 Norman19 结果来源。

项目适配边界仍按仓库记录执行：固定拆分、HVG 一致性、504/504 几何非负投影审计和 `n_perts=105` 等数值均来自 `data/v13/step5_*`。仓库没有 Step5_Norman19/runs/trace.json，因此本页不生成或暗示不存在的训练/验证损失曲线。
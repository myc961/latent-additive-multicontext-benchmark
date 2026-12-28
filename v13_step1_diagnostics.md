# v13 Step1 diagnostics

CPU-only BMDC decomposition and direction-C audit.

Data [decomp](data/v13/step1_bmdc3h_decomp.csv), [Track C](data/v13/step1_trackc_n09.csv), and [alignment](data/v13/step1_direction_alignment.csv).


## 方法出处与项目适配边界

- Layer Normalization：Jimmy Lei Ba、Jamie Ryan Kiros、Geoffrey E. Hinton（2016），[arXiv:1607.06450](https://arxiv.org/abs/1607.06450)，DOI [10.48550/arXiv.1607.06450](https://doi.org/10.48550/arXiv.1607.06450)。该论文是 LayerNorm 的方法来源，BMDC 3h 的公共/特异向量拆解和原点审计属于本项目适配。
- Norman 等（2019），Science，DOI [10.1126/science.aax4438](https://doi.org/10.1126/science.aax4438)。其 Perturb-seq 遗传互作数据背景用于解释方向级组合任务，不为本页 D_sub、D_tri、R_BC 诊断提供独立方法学背书。

项目适配边界：54 组 BMDC LPS 3h 向量分解、原点前后 ratio/additivity 以及方向 C 的 Spearman/置换/AUROC 均来自 data/v13/step1_*。D_sub 对 ΔCos 的 rho=+0.2289、p=0.0369 是本仓库审计结果，不能扩展为因果或跨数据集结论。仓库未发现 Step1 trace/history 文件。

# v13 Step3 GeoLA-Flow

N09 plus a condition residual flow is compared with the frozen LA baselines across six biological contexts.

[Groups](data/v13/step3_groups.csv), [background summary](data/v13/step3_background_summary.csv), [directions](data/v13/step3_directions.csv), [pairwise tests](data/v13/step3_pairwise_tests.json).

![Cosine summary](plots/v13_step3_geola_flow.png)

![Paired scatter](plots/v13_step3_geola_flow_scatter.png)

## 方法出处与项目适配边界

- Flow Matching：Yaron Lipman、Ricky T. Q. Chen、Heli Ben-Hamu、Maximilian Nickel、Matt Le（2023），ICLR，见 [OpenReview](https://openreview.net/forum?id=PqvMRDCJT9t) 与 [arXiv:2210.02747](https://arxiv.org/abs/2210.02747)。论文提出以条件概率路径回归向量场的 flow matching，支撑本页将条件残差流作为分布侧对照的概念来源。
- PerturBench：Yan Wu 等（2025），NeurIPS 38 Datasets and Benchmarks Track，DOI [10.52202/085713-3225](https://doi.org/10.52202/085713-3225)，预印本 [arXiv:2408.10609](https://arxiv.org/abs/2408.10609)，官方代码 [altoslabs/perturbench](https://github.com/altoslabs/perturbench)。该基准强调跨数据集、MMD/排名等统一评估，本页的六背景表沿用其“指标分开报告”的原则。

项目适配边界：GeoLA-Flow、Base+CondFlowRes、Base+LA-FMM、N09+MeanCorr 的组合命名和逐背景统计是本仓库适配，没有独立论文可归属。TrackB 未中心化 same_r 与负表达截断注记均保留原始 CSV 口径，不从上述论文推断生物学结论。

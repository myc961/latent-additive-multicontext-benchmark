# v13 external official neural baselines

PerturBench LinearAdditive and DecoderOnly baselines, including NoLN plus StepEMA, are listed for Step4 and Step6.

[Step4 groups](data/v13/step4_groups.csv), [Step4 summary](data/v13/step4_summary.csv), [Step6 groups](data/v13/step6_groups.csv), [Step6 summary](data/v13/step6_summary.json).

![Step4](plots/v13_step4_external_baselines.png)

![Step6](plots/v13_step6_external_baselines.png)

![Paired scatter](plots/v13_step4_decoder_scatter.png)

![Paired scatter](plots/v13_step6_decoder_scatter.png)

## 方法出处与项目适配边界

- PerturBench：Yan Wu 等（2025），NeurIPS 38，DOI [10.52202/085713-3225](https://doi.org/10.52202/085713-3225)，[arXiv:2408.10609](https://arxiv.org/abs/2408.10609)，官方实现 [altoslabs/perturbench](https://github.com/altoslabs/perturbench)。该工作提供官方基线、数据划分和多指标评测背景，本页只读取 Step4/Step6 已封存 CSV。
- GEARS：Yusuf Roohani、Kexin Huang、Jure Leskovec（2024），Nature Biotechnology 42:927–935，DOI [10.1038/s41587-023-01905-6](https://doi.org/10.1038/s41587-023-01905-6)，[官方论文页](https://www.nature.com/articles/s41587-023-01905-6)。GEARS 以基因关系图预测未见多基因扰动，作为外部神经基线的背景，不等同于本页 DecoderOnly 结果。
- scGPT：Bowen Cui 等（2024），Nature Methods 21:1470–1480，DOI [10.1038/s41592-024-02201-0](https://doi.org/10.1038/s41592-024-02201-0)，[官方代码](https://github.com/bowang-lab/scGPT)。其 Transformer 预训练任务与本页 DecoderOnly 外部架构有关联，但没有把 scGPT 训练结果写入本仓库表格。

项目适配边界：LinearAdditive_Official、DecoderOnly_Official、DecoderOnly_NoLN_StepEMA 及六背景迁移对照均是本项目读取的官方基线结果和项目内 NoLN/StepEMA 适配。仓库未提供完整 Step4/Step6 trace.json，无法生成真实 loss 曲线，保留四张现有柱状/散点图并登记缺口。

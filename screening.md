# v12 Cosine 漏斗与小规模门控全记录

[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [散点图索引](plots/README.md) · [损失曲线索引](byloss/plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

> **口径隔离声明**：本页全部 27 项记录均属于**小规模门控初筛（Screening Funnel）**，与首页的 24 方向 × 6 种子全量正式验收严格分表隔离，绝不将初筛增益当作全量结论。**每一项候选方法均可点击进入对应 `methods/<method_id>.md` 独立详情页**，查阅完整 5 大板块（方法机制、折×种子明细、反例审计、配对散点图及真实训练损失曲线/零训练诊断图）。

## 两阶段门控协议演进

1. **旧门控（Batch 1–4v2，4 折 × 2 种子）**：每库仅取 2 折 × 2 种子 = 4 组快速筛查，暴露出小样本过拟合与重训基线偏移问题——[`M11e_Muon_DecOnly`](methods/M11e.md) 在旧门控双库大涨（+0.0231 / +0.0529 vs `Base_Official`），但放上全量 144 组后在两库**全部低于封存基线**（`-0.002171` / `-0.004015`）。
2. **硬门控（Batch 5v2–7，8 折 × 3 种子）**：升级为双库最困难 8 折（每库 4 折）× 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，严格使用与官方 `fit.py` 一致的训练流程并直接配对 `Base_Sealed`。在该硬门控下仅 [`N06`](methods/N06.md) 与 [`N09`](methods/N09.md) 过线；全量 144 组与 6 背景 84 方向复核证实，唯独 **[N09（NoLN + StepEMA）](methods/N09.md)** 实现跨双库与跨背景的同步改善。

<a id="figures"></a>

[放大图](plots/screening_funnel_v12.png)

![v12 Cosine 漏斗 27 项初筛与全量复核](plots/screening_funnel_v12.png)

## 一、Batch 1–4v2（旧 4 折 × 2 种子门控，15 项干净记录）

| 批次 | 方法（点击查看详情页） | 每库组数 | 参照臂 | GSE90063 Cos (Δ vs 参照) | GSE90063 RMSE | GSE211862 Cos (Δ vs 参照) | GSE211862 RMSE | 门控结论 | 淘汰/通过与事故说明 |
|---|---|---:|---|---:|---:|---:|---:|---|---|
| Batch1_CPU | [`M01_CIPHER_FDT`](methods/M01.md) | 4 | Base | 0.7512 (-0.0007) | 0.0892 | 0.5768 (+0.0000) | 0.0936 | `FAIL` | CPU zero-retrain; GSE90063 slightly negative, GSE211862 zero delta |
| Batch1_CPU | [`M02_GenePT_STRING_LOO_Alpha`](methods/M02.md) | 4 | Base | 0.7519 (+0.0000) | 0.0879 | 0.5688 (-0.0080) | 0.0936 | `FAIL` | GenePT 9/10 coverage (Stat3 missing); GSE211862 -0.007975 |
| Batch1_CPU | [`M03_Zo1_KernelHead`](methods/M03.md) | 4 | Base | 0.7518 (-0.0001) | 0.0880 | 0.5768 (+0.0000) | 0.0936 | `FAIL` | CPU zero-retrain; negligible or negative delta |
| Batch2_GPU_v2 | [`M04_Meta_6to1_Episodic`](methods/M04.md) | 4 | Base_Fresh | 0.7406 (-0.0016) | 0.0900 | 0.6175 (-0.0176) | 0.0922 | `FAIL` | v1 under-converged (3 epochs); v2 converged negative on both datasets vs Base_Fresh |
| Batch2_GPU_v2 | [`M05_PB_LogFC_Align`](methods/M05.md) | 4 | Base_Fresh | 0.7335 (-0.0087) | 0.0907 | 0.6026 (-0.0324) | 0.0880 | `FAIL` | v2 converged negative on both datasets vs Base_Fresh |
| Batch2_GPU_v2 | [`M06_GLS_CondBalance`](methods/M06.md) | 4 | Base_Fresh | 0.7221 (-0.0201) | 0.0935 | 0.6257 (-0.0094) | 0.0915 | `FAIL` | v2 converged negative on both datasets vs Base_Fresh |
| Batch2_GPU_v2 | [`M07_Algebraic_Closure`](methods/M07.md) | 4 | Base_Fresh | 0.5493 (-0.1929) | 0.1451 | 0.3931 (-0.2420) | 0.1472 | `FAIL` | Severe degradation on both datasets (-0.1929 / -0.2420 vs Base_Fresh) |
| Batch3_GPU | [`M08_DRIFT_SplitCell`](methods/M08.md) | 4 | Base_Fresh | 0.7380 (+0.0053) | 0.0909 | 0.6094 (+0.0121) | 0.0911 | `FAIL` | Modest vs Base_Fresh (+0.0053 / +0.0121), below Base_Sealed on GSE90063 |
| Batch3_GPU | [`M09_ZeroAnchor_DeltaDec`](methods/M09.md) | 4 | Base_Fresh | 0.7373 (+0.0045) | 0.0905 | 0.6205 (+0.0231) | 0.0927 | `FAIL` | Below Base_Sealed on GSE90063; did not pass gate |
| Batch3_GPU | [`M10_Sinkhorn_OT_Pairing`](methods/M10.md) | 4 | Base_Fresh | 0.7326 (-0.0002) | 0.0928 | 0.5526 (-0.0447) | 0.1057 | `FAIL` | Negative on both datasets vs Base_Fresh |
| Batch3_GPU | [`M11_Muon_Spectral`](methods/M11.md) | 4 | Base_Fresh | 0.7458 (+0.0130) | 0.0887 | 0.6530 (+0.0556) | 0.0903 | `ADVANCE_TO_B4` | Passed Batch3 screen; advanced to Batch4 official-base alignment |
| Batch3_GPU | [`M12_ASAM_SWA`](methods/M12.md) | 4 | Base_Fresh | 0.7364 (+0.0037) | 0.0917 | 0.6376 (+0.0402) | 0.0926 | `FAIL` | Positive on GSE211862, weaker on GSE90063 vs Base_Sealed |
| Batch4_v2_Clean | [`M11a_Muon_DecEncOnly`](methods/M11a.md) | 4 | Base_Official | 0.7617 (+0.0279) | 0.0856 | 0.6065 (+0.0306) | 0.0875 | `FAIL` | Batch4 v1 lacked clean alignment; v2 failed gate (GSE90063 win=1/4) |
| Batch4_v2_Clean | [`M11c_Muon_SWA`](methods/M11c.md) | 4 | Base_Official | 0.7588 (+0.0250) | 0.0860 | 0.6325 (+0.0566) | 0.0879 | `PASS_OLD_GATE` | Passed old 4-fold gate vs Base_Official (note Base_Official trailed Base_Sealed by -0.0181 on GSE90063) |
| Batch4_v2_Clean | [`M11e_Muon_DecOnly`](methods/M11e.md) | 4 | Base_Official | 0.7570 (+0.0231) | 0.0860 | 0.6288 (+0.0529) | 0.0875 | `PASS_OLD_GATE_FAIL_FULL144` | Advanced to Stage3 Full144 and FAILED (-0.002171 / -0.004015 vs Base_Sealed) |

## 二、Batch 5v2–7（硬门控 8 折 × 3 种子，12 项记录）

| 批次 | 方法（点击查看详情页） | 每库组数 | 参照臂 | GSE90063 Cos (Δ vs 参照) | GSE90063 RMSE | GSE211862 Cos (Δ vs 参照) | GSE211862 RMSE | 门控结论 | 淘汰/通过与事故说明 |
|---|---|---:|---|---:|---:|---:|---:|---|---|
| Batch5_Hard8_v2 | [`N01_GEARS_GraphProp`](methods/N01.md) | 12 | Base_Sealed | 0.6407 (-0.0001) | 0.1176 | 0.5043 (-0.0805) | 0.1208 | `FAIL` | Hardened 8-fold x 3-seed gate; negative on GSE211862 (-0.0805) |
| Batch5_Hard8_v2 | [`N02_PertMix_Hypercube`](methods/N02.md) | 12 | Base_Sealed | 0.6397 (-0.0011) | 0.1176 | 0.5492 (-0.0357) | 0.1261 | `FAIL` | Hardened 8-fold x 3-seed gate; negative on both datasets |
| Batch5_Hard8_v2 | [`N03_CosineLR_EMA`](methods/N03.md) | 12 | Base_Sealed | 0.5895 (-0.0513) | 0.1492 | 0.4089 (-0.1759) | 0.2161 | `FAIL` | Severe Cosine/RMSE drop under cosine schedule |
| Batch5_Hard8_v2 | [`N04_SafeDecMuon_EMA`](methods/N04.md) | 12 | Base_Sealed | 0.2816 (-0.3592) | 0.3213 | -0.0870 (-0.6718) | 0.6979 | `FAIL` | Catastrophic divergence under hardened fit.py alignment |
| Batch6_Hard8 | [`N05_ZeroOrigin_PertCenter`](methods/N05.md) | 12 | Base_Sealed | 0.6391 (-0.0017) | 0.1178 | 0.6013 (+0.0165) | 0.1140 | `FAIL` | GSE211862 +0.0165 but GSE90063 -0.0017 and RMSE worsened |
| Batch6_Hard8 | [`N06_StepEMA_FitPy`](methods/N06.md) | 12 | Base_Sealed | 0.6452 (+0.0044) | 0.1166 | 0.6112 (+0.0263) | 0.1073 | `PASS_GATE_TO_STAGE4` | First hardened-gate pass (+0.0044 / +0.0264); Stage4 Full144: +0.000724 / +0.008507 |
| Batch6_Hard8 | [`N07_CleanPert_AdamW`](methods/N07.md) | 12 | Base_Sealed | 0.6382 (-0.0026) | 0.1174 | 0.5452 (-0.0396) | 0.1255 | `FAIL` | Negative on both datasets under hardened gate |
| Batch6_Hard8 | [`N08_PseudoHuber_Recon`](methods/N08.md) | 12 | Base_Sealed | 0.5885 (-0.0523) | 0.1244 | 0.5005 (-0.0843) | 0.1157 | `FAIL` | Large drop on both datasets (-0.0523 / -0.0843) |
| Batch7_StepEMA_Plus | [`N09_StepEMA_NoLN_PertEnc`](methods/N09.md) | 12 | Base_Sealed | 0.6577 (+0.0169) | 0.1141 | 0.6080 (+0.0232) | 0.1031 | `PASS_GATE_AND_FULL_6CTX` | Strongest dual gain (+0.0169 / +0.0232; RMSE -0.0032 / -0.0066); passed Stage5/6/7 |
| Batch7_StepEMA_Plus | [`N10_ScheduleFree_Adam`](methods/N10.md) | 12 | Base_Sealed | 0.1638 (-0.4770) | 0.3415 | 0.1107 (-0.4741) | 0.3853 | `INCIDENT_ZERO_GRAD_BUG` | Implementation incident: opt=None branch omitted zero_grad; invalid as method evaluation |
| Batch7_StepEMA_Plus | [`N11_StepEMA_MultiCtrl_K4`](methods/N11.md) | 12 | Base_Sealed | 0.6416 (+0.0008) | 0.1175 | 0.5921 (+0.0073) | 0.1111 | `FAIL` | Underperformed N06 on both datasets; higher RMSE |
| Batch7_StepEMA_Plus | [`N12_StepEMA_InputGeneDrop`](methods/N12.md) | 12 | Base_Sealed | 0.6455 (+0.0047) | 0.1168 | 0.5976 (+0.0127) | 0.1085 | `FAIL` | Underperformed N06 on GSE211862; minimal gain over N06 on GSE90063 |

## 三、已查明并归档的三起实现/门控事故（诚实披露）

| 事故批次 | 现象 | 根因定位 | 处置与规范 |
|---|---|---|---|
| `Batch2` 首版（[M04](methods/M04.md)–[M07](methods/M07.md)） | `Base_Fresh` 在两库仅达 0.5226 / 0.1639（远未收敛） | 初版门控误设仅训练 3 epochs，把欠拟合对比当作方法评估 | 整批废弃，重跑完全收敛版 `Batch2_v2_converged`（上表仅采用 v2 数据）。 |
| `Batch4` 首版（[M11a](methods/M11a.md)–[M11e](methods/M11e.md)） | `Base_Official` 与封存 `Base_Sealed` 偏差超容差且 Muon 参数组未完全对齐 | 优化器分层与官方 `fit.py` 存在残余差异 | 重跑干净版 `Batch4_v2_OfficialBase_MuonClean`；并将过线的 [M11e](methods/M11e.md) 送入 Stage 3 全量 144 组接受证伪检验，最终确认全量失败并升级为 8 折硬门控。 |
| `Batch7` [`N10_ScheduleFree_Adam`](methods/N10.md) | Cosine 暴跌至 0.1638 / 0.1107，RMSE 暴涨至 0.3415 / 0.3853 | 训练循环中 `if sf is not None: set_y(...) elif opt is not None: opt.zero_grad(...)` 导致 `opt=None` 分支全程漏调 `zero_grad()`，梯度跨步无限累加 | **标记为实现事故（`INCIDENT_ZERO_GRAD_BUG`）**，明确不将其作为对 Schedule-Free Adam 方法本身的学术否定依据。 |

原始汇总与逐组明细见 [data/screening_funnel.csv](data/screening_funnel.csv) 与 [data/screening_v12_groups.csv](data/screening_v12_groups.csv)。

[GSE90063 · 12方向](README.md#ranking) · [GSE211862 · 12方向](gse211862.md#ranking) · [历史9方向子集](small9.md#ranking) · [六背景84方向](contexts6.md#contexts) · [初筛漏斗](screening.md) · [散点图索引](plots/README.md) · [损失曲线索引](byloss/plots/README.md) · [方法与出处](sources.md) · [指标定义](columns.md) · [数据与复算](data/README.md)

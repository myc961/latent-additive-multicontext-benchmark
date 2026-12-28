# -*- coding: utf-8 -*-
"""Complete structured metadata registry for all 35 methods in latent-additive-multicontext-benchmark.

Every entry is strictly grounded in recorded source implementations, audit receipts, and empirical CSVs.
Distinguishes paper ideas, project adaptations, and internal mechanism hypotheses.
"""

FORMAL_METHODS = [
    "Base",
    "N09",
    "N09a",
    "N06",
    "M11e",
    "Stage2-CondFlowRes",
    "LA-FMM",
    "Linear-Ridge",
    "TrackA-SoftVeto",
    "09",
    "10",
]

SCREENING_ONLY_METHODS = [
    "M01", "M02", "M03",
    "M04", "M05", "M06", "M07",
    "M08", "M09", "M10", "M11", "M12",
    "M11a", "M11c",
    "N01", "N02", "N03", "N04",
    "N05", "N07", "N08",
    "N10", "N11", "N12",
]

ALL_METHODS = FORMAL_METHODS + SCREENING_ONLY_METHODS

# Map full CSV method name -> page ID
CSV_METHOD_TO_ID = {
    "Base_Sealed": "Base",
    "Base": "Base",
    "N09_StepEMA_NoLN_PertEnc": "N09",
    "N09a_NoLN_PertEnc_Only": "N09a",
    "N06_StepEMA_FitPy": "N06",
    "M11e_Muon_DecOnly": "M11e",
    "Stage2_CondFlowRes": "Stage2-CondFlowRes",
    "FMM_NonNeg_MeanCorr": "LA-FMM",
    "FMM_Raw": "LA-FMM",
    "Linear-Ridge-Additive-MeanCorr": "Linear-Ridge",
    "Clean-SoftVeto-ExtBio:clean_latent_anchor": "TrackA-SoftVeto",
    "Clean-HardPrior-ExtBio:clean_latent_anchor": "TrackA-SoftVeto",
    "09_CenteredSinkhorn": "09",
    "10_PureMongeGap": "10",
    "M01_CIPHER_FDT": "M01",
    "M02_GenePT_STRING_LOO_Alpha": "M02",
    "M03_Zo1_KernelHead": "M03",
    "M04_Meta_6to1_Episodic": "M04",
    "M05_PB_LogFC_Align": "M05",
    "M06_GLS_CondBalance": "M06",
    "M07_Algebraic_Closure": "M07",
    "M08_DRIFT_SplitCell": "M08",
    "M09_ZeroAnchor_DeltaDec": "M09",
    "M10_Sinkhorn_OT_Pairing": "M10",
    "M11_Muon_Spectral": "M11",
    "M12_ASAM_SWA": "M12",
    "M11a_Muon_DecEncOnly": "M11a",
    "M11c_Muon_SWA": "M11c",
    "N01_GEARS_GraphProp": "N01",
    "N02_PertMix_Hypercube": "N02",
    "N03_CosineLR_EMA": "N03",
    "N04_SafeDecMuon_EMA": "N04",
    "N05_ZeroOrigin_PertCenter": "N05",
    "N07_CleanPert_AdamW": "N07",
    "N08_PseudoHuber_Recon": "N08",
    "N10_ScheduleFree_Adam": "N10",
    "N11_StepEMA_MultiCtrl_K4": "N11",
    "N12_StepEMA_InputGeneDrop": "N12",
}

METHOD_SPECS = {
    # ==================== 11 FORMAL / FULL-SCALE / BASELINE METHODS ====================
    "Base": {
        "title": "原版 LA（Base_Sealed）· 共同封存基线",
        "short_name": "原版 LA（Base_Sealed）",
        "csv_name": "Base_Sealed",
        "category": "原版基线",
        "scope_type": "formal_6ctx",
        "position": "①–⑤ 完整原版主干",
        "backbone_preserved": "原版基线本体：保留两层 MLP `gene_encoder`（width=128, latent=32）、两层 MLP `pert_encoder`（含两层无仿射 `LayerNorm`）、潜向量逐维相加 `z_gene + z_pert` 与两层 MLP `decoder`。",
        "mechanism": (
            "PerturBench 官方 LatentAdditive 基线实现。前向路径为："
            "`z_cell = gene_encoder([x_ctrl, cov])`，`z_pert = pert_encoder(dose)`，"
            "`x_hat = decoder([z_cell + z_pert, cov])`；"
            "损失为单细胞逐基因 MSE 求和均值（`Adam lr=3e-4, wd=1e-8`，官方早停 `patience=50`）。"
            "关键结构诊断：其 `pert_encoder` 中默认包含两层 `nn.LayerNorm(elementwise_affine=False)`，"
            "会将 1/2/3 靶扰动向量强行投影到定长球面，成为漏洞一（剂量缩放破坏）的直接结构根源。"
        ),
        "added_params": "0（原版主干基线）",
        "inference_active": "原版主干前向推理",
        "vuln_link": "[漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md) · [漏洞二 · 减法失效](../diagnostics/target-specificity.md) · [漏洞三 · 方差坍缩](../diagnostics/within-batch-variance.md)",
        "source_ref": "论文原版实现：PerturBench（LatentAdditive 官方架构与 `fit.py` 训练协议）。",
        "degradation_note": (
            "1) 批内方差极端坍缩（主两库批内方差比仅 `3.91e-7` 与 `8.84e-8`，4 新背景均为 `~0` 级）；"
            "2) `pert_encoder` 无仿射 LayerNorm 压扁 3:1 范数比例并抬高组合可加性误差（GSE211862 `add_err=0.7488`）；"
            "3) 在弱信号或强共线靶点（如 `panel1__GSE211862_Pou5f1`、`K562 13d`）上单靶零测 Cosine 接近 0 甚至为负。"
        ),
        "scatter_plot": "../plots/scatter_Base.png",
        "curve_mode": "full_dual",
        "curve_plots": ["../byloss/plots/GSE90063_Base.png", "../byloss/plots/GSE211862_Base.png"],
        "verdict": "BASELINE_SEALED（共同封存基线）",
        "preproc": "主两库：`GSE90063` 7 批等权 + `GSE211862` 单批（2,000 基因 log1p）；Stage 7 四新背景：`panel_sum_10000_log1p`（GSE211862 24h/72h）与 `full_gene_sum_10000_log1p`（BMDC 3h / K562 13d）。",
    },
    "N09": {
        "title": "N09（NoLN ＋ StepEMA）· v12 主干与优化协同突破",
        "short_name": "N09 NoLN＋StepEMA",
        "csv_name": "N09_StepEMA_NoLN_PertEnc",
        "batch_id": "Batch7_StepEMA_Plus",
        "category": "v12 主干突破（全量 + 6 背景泛化）",
        "scope_type": "formal_6ctx_and_gate",
        "position": "② 扰动编码（去 LN）＋ ⑥ 步级参数平均（StepEMA）",
        "backbone_preserved": "完全保留原版双编码器、潜向量逐维相加与原解码器；未引入任何外部模型、后处理或新增推理分支。",
        "mechanism": (
            "两项零新增参数改动协同生效：\n"
            "1. **结构主干改动（NoLN，推理期直接生效）**：将 `pert_encoder` 内部两层无仿射 "
            "`nn.LayerNorm(elementwise_affine=False)` 替换为 `nn.Identity()`，解除对扰动潜向量 L2 范数的球面锁定，"
            "恢复单靶/双靶/三靶的线性幅度缩放与加性几何（`z_pert(A+B+C) ≈ z_pert(A)+z_pert(B)+z_pert(C)`）；\n"
            "2. **优化稳定改动（StepEMA，训练期参数平均）**：在官方 `fit.py` 同口径循环内维护步级指数移动平均权重 "
            "`θ_ema ← d_t · θ_ema + (1 - d_t) · θ_t`，衰减系数 `d_t = min(0.995, (1 + t) / (10 + t))`，"
            "验证选轮与最终推理均使用 `θ_ema`。"
        ),
        "added_params": "0（替换两层无仿射 LayerNorm 为 Identity，0 新增权重参数）",
        "inference_active": "是（NoLN 在推理期主干前向路径内直接生效；StepEMA 决定最终收敛权重）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动编码器 LayerNorm 破坏剂量缩放](../diagnostics/pert-encoder-layernorm.md)",
        "source_ref": "项目内部机制诊断与 2×2 因子消融核心发现（结合 Polyak/StepEMA 经典参数平均思路与本项目对 PerturBench `pert_encoder` 球面瓶颈的原创定位）。",
        "degradation_note": (
            "1) `GSE90063_BMDC_LPS_3h` 上 Cosine 18/18 方向全胜（+0.033612）且 RMSE 下降，但 `win_public_mean` 由 16/54 降至 7/54、`same_r` 微降 -0.003566；\n"
            "2) `GSE211862_rep1_72h` 上 Cosine 几乎持平（+0.000122，置换 p=0.985），仅 RMSE 稳健下降（-0.002888）；\n"
            "3) 主库 `panel1/2__GSE211862_Pou5f1` 仍存在约 -0.017 负波动，证实仅靠 NoLN+StepEMA 不能单独解决弱信号单靶可辨识性上限。"
        ),
        "scatter_plot": "../plots/scatter_N09.png",
        "extra_plots": [
            ("2×2 因子消融与潜空间几何修复", "../plots/factorial_2x2_n09.png"),
            ("六背景 84 方向跨背景泛化实测", "../plots/contexts6_n09_vs_base.png"),
        ],
        "curve_mode": "full_dual",
        "curve_plots": ["../byloss/plots/GSE90063_N09.png", "../byloss/plots/GSE211862_N09.png"],
        "verdict": "PASS_GATE_AND_FULL_6CTX（主两库 + 4 新背景 68/84 方向胜出，唯一通过全量与跨背景泛化的主干方案）",
        "preproc": "Batch 7 硬门控 + Stage 5/6 主两库（GSE90063 7 批等权 / GSE211862 单批）；Stage 7 四新背景（`panel_sum_10000_log1p` 144 组 + `full_gene_sum_10000_log1p` 216 组）。",
    },
    "N09a": {
        "title": "N09a（仅去扰动 LN）· 2×2 消融结构单因素臂",
        "short_name": "N09a 仅去扰动 LN",
        "csv_name": "N09a_NoLN_PertEnc_Only",
        "category": "v12 2×2 消融臂（全量 144 组）",
        "scope_type": "formal_main24",
        "position": "② 扰动编码（仅去 LN，无 StepEMA）",
        "backbone_preserved": "完全保留原版双编码器、潜向量相加与原解码器，仅关闭 `pert_encoder` 两层无仿射 LayerNorm。",
        "mechanism": (
            "2×2 因子消融中的纯结构单因素臂：仅将 `pert_encoder` 内两层无仿射 `LayerNorm` 替换为 `Identity`，"
            "完全关闭 StepEMA，保持原始 `Adam(lr=3e-4, wd=1e-8)` 与 `patience=50` 早停规则，用于严格隔离 NoLN 的独立效应。"
        ),
        "added_params": "0（替换两层无仿射 LayerNorm 为 Identity）",
        "inference_active": "是（NoLN 在推理期主干前向路径内直接生效）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动编码器 LayerNorm 破坏剂量缩放](../diagnostics/pert-encoder-layernorm.md)",
        "source_ref": "项目内部 Stage 6 2×2 因子消融单因素对照（隔离 N09 中结构改动的独立贡献）。",
        "degradation_note": (
            "单去 LN 在双库显著降低 RMSE（-0.001239 / -0.005564）并修复范数比（1.96→2.55）与可加误差（0.749→0.564），"
            "但缺少 StepEMA 平滑时，解除球面约束后的单步梯度波动会放大弱效应靶点震荡，"
            "导致 GSE211862 均值 Cosine 略降 -0.002459（最差集中于 `panel1/2_Pou5f1`）。"
        ),
        "scatter_plot": "../plots/scatter_N09a.png",
        "curve_mode": "full_dual",
        "curve_plots": ["../byloss/plots/GSE90063_N09a.png", "../byloss/plots/GSE211862_N09a.png"],
        "verdict": "ABLATION_ARM_PASS（2×2 结构主效应显著驱动 RMSE↓ 与几何修复，需与 StepEMA 协同）",
        "preproc": "Stage 6 主两库 24 方向 × 6 种子 = 144 组（GSE90063 7 批等权 / GSE211862 单批，与 Base_Sealed 完全同口径）。",
    },
    "N06": {
        "title": "N06（仅 StepEMA）· 2×2 消融优化单因素臂",
        "short_name": "N06 StepEMA",
        "csv_name": "N06_StepEMA_FitPy",
        "batch_id": "Batch6_Hard8",
        "category": "v12 2×2 消融臂（硬门控 + 全量 144 组）",
        "scope_type": "formal_main24_and_gate",
        "position": "⑥ 参数平均（StepEMA，保留原版 LN）",
        "backbone_preserved": "原版网络结构与前向计算 100% 不变（保留 `pert_encoder` 两层 LayerNorm），仅在训练期维护步级 EMA 影子权重。",
        "mechanism": (
            "2×2 因子消融中的纯优化单因素臂：网络架构与损失函数完全同原版 `fit.py`，"
            "仅在每次 Adam 优化器更新后执行步级指数移动平均：`θ_ema ← d_t · θ_ema + (1 - d_t) · θ_t`，"
            "`d_t = min(0.995, (1 + t) / (10 + t))`。每轮以 `θ_ema` 计算验证集 MSE 决定早停与最佳检查点。"
        ),
        "added_params": "0（推理期参数量与结构与原版完全一致；训练期维护 1 份 EMA 影子副本）",
        "inference_active": "仅通过训练期平滑后的最终权重生效（无新增推理模块或前向改动）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动编码器 LayerNorm 破坏剂量缩放](../diagnostics/pert-encoder-layernorm.md)（优化稳定对照）",
        "source_ref": "经典步级指数移动平均（Polyak-Ruppert / StepEMA）在 PerturBench `fit.py` 同口径循环上的项目适配。",
        "degradation_note": (
            "双库不对称且不修 RMSE：在 GSE211862 上 Cosine 显著提升 +0.008507，但在 GSE90063 12 向仅微升 +0.000724（p=0.490）、"
            "P2–P4 9 向甚至微跌 -0.001320；双库 RMSE 均微升（+0.000251 / +0.000596），"
            "且 3:1 范数比（1.968）与可加误差（0.780）均未改善。"
        ),
        "scatter_plot": "../plots/scatter_N06.png",
        "curve_mode": "full_dual",
        "curve_plots": ["../byloss/plots/GSE90063_N06.png", "../byloss/plots/GSE211862_N06.png"],
        "verdict": "PASS_GATE_TO_STAGE4 / ABLATION_ARM（硬门控首个过线；全量证实在双库不均衡，作 2×2 优化对照臂）",
        "preproc": "Batch 6 硬门控（8 折 × 3 种子）+ Stage 4/6 主两库全量 144 组（GSE90063 7 批等权 / GSE211862 单批）。",
    },
    "M11e": {
        "title": "M11e（Decoder-Muon）· 全量 144 组失败反例（FAIL_GATE）",
        "short_name": "M11e Decoder-Muon",
        "csv_name": "M11e_Muon_DecOnly",
        "batch_id": "Batch4_v2_Clean",
        "category": "v12 全量证伪反例（Stage 3 FAIL_GATE）",
        "scope_type": "formal_main24_and_gate",
        "position": "⑥ 优化器（仅解码器 2D 权重用 Muon）",
        "backbone_preserved": "网络结构与前向计算 100% 保持原版 LatentAdditive 不变，仅替换解码器 2D 权重矩阵的优化器更新规则。",
        "mechanism": (
            "仅对 `decoder` 内的 2D 线性层权重应用 Muon 正交动量更新："
            "动量缓冲 `B ← 0.95 B + g`，Nesterov 梯度 `G = g + 0.95 B`，"
            "归一化后执行 5 步 Newton-Schulz 五次多项式正交化（系数 `3.4445, -4.7750, 2.0315`），"
            "学习率缩放 `lr = 3e-4 × 0.2 × sqrt(max(m, n))`，权重衰减 `1e-4`；"
            "其余全部参数（`gene_encoder`、`pert_encoder` 及全部偏置/1D 参数）维持原版 Adam。"
        ),
        "added_params": "0（仅优化器状态变更；无新增模型参数）",
        "inference_active": "仅影响训练后权重（无推理期新增模块）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（旧门控假阳性全量证伪反例）",
        "source_ref": "论文/社区方法：Muon 正交更新优化器（Jordan et al., 2024）的项目分层适配（仅解码器 2D 参数）。",
        "degradation_note": (
            "旧 4 折 × 2 种子门控叠加 `Base_Official` 重训偏移（-0.0181）产生了显著假阳性（+0.0231 / +0.0529）；"
            "扩至 Stage 3 全量 144 组后在 GSE90063 12 向（-0.002171）、P2–P4 9 向（-0.005934，p=0.0052）"
            "与 GSE211862 12 向（-0.004015）**全部退步**，其中 `panel2__GSE211862_Pou5f1` 暴跌 -0.100107。"
            "直接推动漏斗升级为 8 折 × 3 种子硬门控。"
        ),
        "scatter_plot": "../plots/scatter_M11e.png",
        "curve_mode": "full_dual",
        "curve_plots": ["../byloss/plots/GSE90063_M11e.png", "../byloss/plots/GSE211862_M11e.png"],
        "verdict": "PASS_OLD_GATE_FAIL_FULL144（Stage 3 全量 144 组判定 FAIL_GATE）",
        "preproc": "Batch 4 v2 旧 4 折门控 + Stage 3 全量 144 组（GSE90063 7 批等权 / GSE211862 单批，与 Base_Sealed 同口径配对）。",
    },
    "Stage2-CondFlowRes": {
        "title": "Stage2_CondFlowRes 与 Base＋MeanCorr · 单细胞条件残差流",
        "short_name": "Stage2_CondFlowRes",
        "csv_name": "Stage2_CondFlowRes",
        "category": "v8 条件残差流（全量 + 6 背景分布保真）",
        "scope_type": "formal_dist_6ctx",
        "position": "⑤ 输出侧条件残差流（冻结原主干均值）",
        "backbone_preserved": "完全冻结原版 LatentAdditive 主干参数与条件均值输出；新增条件残差流仅建模零均值单细胞残差分布，不篡改主干均值预测（作为⑤输出后置分布模块单列，不冒充主干均值改进）。",
        "mechanism": (
            "针对漏洞三（批内方差坍缩）的两阶段解耦方案：\n"
            "1. 在每折每粒种子的**训练可见条件**残差上拟合冻结的 32 维 PCA 坐标（`pca_components=32`），评测阶段绝不在测试集重拟合 PCA；\n"
            "2. 在冻结 PCA 空间训练条件流匹配网络（`flow_params = 16,544`），以扰动码与批次为条件将标准高斯噪声传输为条件相关单细胞残差；\n"
            "3. 投回 2,000 维基因空间叠加至冻结的原版 LA 条件均值，并执行非负截断与逐基因精确均值回调（保证 Cosine logFC 与 RMSE 零退步）。\n"
            "同期设立零训练对照 **`Base＋MeanCorr`**（锚点 `#meancorr`）：不训练流模型，直接复用同批训练对照细胞的中心化残差并做相同非负校均，用以剥离纯对照离散度复用与条件残差流的净增益差。"
        ),
        "added_params": "16,544（冻结主干外独立条件残差流 MLP，PCA=32 维）；`Base＋MeanCorr` 为 0 新增参数",
        "inference_active": "是（推理期生成扰动条件单细胞残差并叠加至冻结主干均值）",
        "vuln_link": "[漏洞三 · 批内方差坍缩与条件残差流](../diagnostics/within-batch-variance.md)",
        "source_ref": "论文思路：Conditional Flow Matching（Lipman et al.）＋ 本项目原创的“冻结均值＋冻结 PCA 条件残差流＋非负精确均值回调”解耦适配。",
        "degradation_note": (
            "1) 设计上冻结主干均值，故无法提升 `Cosine logFC`、`RMSE`、`same_r` 或 `win_public_mean`（严格零退步、亦零增益）；\n"
            "2) 在 `MMD PCA` 单一指标上，因零训练 `MeanCorr` 在多数背景上本身已接近对照方差，CondFlow 的 `MMD PCA` 仅在 84/324 组低于 `MeanCorr`，其核心净优势体现在高阶二阶结构（6/6 背景 `var_r` 与 `cov Fro` 全胜 `MeanCorr`，5/6 背景 `Top-50 W1` 更低）。"
        ),
        "scatter_plot": "../plots/scatter_Stage2_CondFlowRes.png",
        "extra_plots": [("六背景四法单细胞分布保真全景对照", "../plots/contexts6_condflow_dist.png")],
        "curve_mode": "full_dual",
        "curve_plots": ["../byloss/plots/GSE90063_Stage2-CondFlowRes.png", "../byloss/plots/GSE211862_Stage2-CondFlowRes.png"],
        "verdict": "PASS_DIST_6CTX（6/6 背景 var_r 与 cov Fro 全面优于 MeanCorr 与 LA+FMM，且均值指标零退步）",
        "preproc": "v7 Track B Full144 + v8 Stage 1 主两库（6 种子）+ v8 Stage 3 四新背景 60 向（3 种子 `[42, 314, 2718]`，官方 `score_base.metric_ctx` 冻结 PCA 口径）。",
    },
    "LA-FMM": {
        "title": "LA＋FMM（Raw / NonNeg_MeanCorr）· 单变量边际流匹配对照",
        "short_name": "LA＋FMM",
        "csv_name": "FMM_NonNeg_MeanCorr",
        "category": "v8 外部分布方法对照（6 背景）",
        "scope_type": "formal_fmm_6ctx",
        "position": "⑤ 分布后处理（单变量边际流匹配）",
        "backbone_preserved": "完全冻结原版 LatentAdditive 主干，在预测均值之上做逐基因一维边际残差后处理对照（外部方法，不属主干加模块）。",
        "mechanism": (
            "复现单变量边际流匹配（Flow Matching Marginals）思想：在冻结原版 LA 均值预测上，基于训练可见条件的逐基因中心化残差拟合逐维一维边际分布映射，"
            "分别评测未校均的原始输出 **`FMM_Raw`**（`#fmm-raw`）与叠加非负截断＋逐基因均值回调的 **`FMM_NonNeg_MeanCorr`**（`#fmm-nonneg`）。"
        ),
        "added_params": "0 主干新增参数（逐基因非参数/分位边际映射后处理）",
        "inference_active": "是（作为输出侧后处理对照）",
        "vuln_link": "[漏洞三 · 批内方差坍缩与条件残差流](../diagnostics/within-batch-variance.md)",
        "source_ref": "外部方法思路复现：单变量边际流匹配（Flow Matching Marginals），作为 `Stage2_CondFlowRes` 的强外部基线对照。",
        "degradation_note": (
            "1) `FMM_Raw` 未做非负与均值回调，在 GSE90063 与 GSE211862 分别产生 19,126 与 5,677 处负表达条目，导致双库 Cosine 大跌 -0.019750 / -0.016234；\n"
            "2) `FMM_NonNeg_MeanCorr` 虽消除均值退步，但逐基因独立流匹配丢失基因间联合协方差，导致 6 个背景批内方差比严重欠离散（仅 `0.14–0.37`，远低于 1.0），"
            "`logvar MAE` 高达 `1.18–2.41`（较 `Stage2_CondFlowRes` 差 3.5–22 倍），`MMD PCA` 全面落后。"
        ),
        "scatter_plot": "../plots/scatter_LA_FMM.png",
        "curve_mode": "zero_retrain_diag",
        "curve_plots": ["../byloss/plots/diag_LA_FMM.png"],
        "zero_retrain_reason": "冻结主干单变量边际残差后处理（无主干重训 epoch 损失日志），改附六背景方差比/LogVar MAE/MMD 真实欠离散诊断图。",
        "verdict": "BASELINE_OUTPERFORMED（6/6 背景严重欠离散，全面落后于 Stage2_CondFlowRes 与 MeanCorr）",
        "preproc": "v8 Stage 1 主两库（144 组）+ v8 Stage 3 四新背景（180 组），严格仅读训练可见条件拟合，无测试集泄露。",
    },
    "Linear-Ridge": {
        "title": "外部透明基线 · Linear-Ridge、Linear-DirectSub 与 Ctrl-Only",
        "short_name": "Linear-Ridge / DirectSub / Ctrl-Only",
        "csv_name": "Linear-Ridge-Additive-MeanCorr",
        "category": "v8 外部透明基线（6 背景）",
        "scope_type": "formal_linear_6ctx",
        "position": "独立外部线性基线（非 LA 主干）",
        "backbone_preserved": "完全独立的透明线性模型（不使用 LatentAdditive 神经网络主干），仅用于标定深度潜空间模型相对简单线性基线的净价值。",
        "mechanism": (
            "1. **`Linear-Ridge-Additive-MeanCorr`（及 `Raw`）**：仅用训练可见条件的基因表达均值矩阵建立线性加性设计矩阵 `X_cond · W ≈ ΔY`，"
            "以闭式岭回归求解单靶效应向量 `W = (XᵀX + λI)⁻¹ Xᵀ ΔY`（超参 `λ` 仅在可见验证集上选择），`MeanCorr` 版进一步叠加同批对照残差以恢复单细胞方差；\n"
            "2. **`Linear-DirectSub`（`#direct-sub`）**：无正则直接代数减法（如 `AB − B` / `AC − C` / `ABC − BC` 平均）推演隐藏单靶；\n"
            "3. **`Ctrl-Only`（`#ctrl-only`）**：直接复刻同批训练对照细胞作为预测，作为零扰动信号下界。"
        ),
        "added_params": "独立线性模型（基因空间 `3 × 2,000 = 6,000` 闭式岭回归系数；不修改 LA 主干）",
        "inference_active": "独立模型直接推理",
        "vuln_link": "[漏洞二 · 减法失效与零训练失败预警](../diagnostics/target-specificity.md)",
        "source_ref": "透明线性可加基线与零扰动对照（项目 v8 Stage 1/3 为回应“简单线性模型是否足够”审稿标准而设）。",
        "degradation_note": (
            "1) 在全部 6/6 生物背景上，全基因 `Cosine logFC` 均显著低于原版 LA（主两库低 -0.0526 / -0.0733，BMDC 3h 低 -0.1591）；"
            "`Linear-DirectSub` 在 GSE90063 上甚至崩塌至 `-0.0208`；\n"
            "2) 诚实披露局部优势：在 `GSE211862_24h`（RMSE 0.1163 vs 0.1224）与 `72h`（RMSE 0.1248 vs 0.1424、`same_r` 0.6789 vs 0.5890）上线性基线表现出较强竞争力，但在 GSE90063 上胜公共均值仍为 `0/72`。"
        ),
        "scatter_plot": "../plots/scatter_Linear_Ridge.png",
        "curve_mode": "zero_retrain_diag",
        "curve_plots": ["../byloss/plots/diag_Linear_Ridge.png"],
        "zero_retrain_reason": "纯 CPU 闭式岭回归 / 代数减法 / 零信号对照（不存在 epoch 级迭代训练/验证损失曲线），改附六背景 Cosine / RMSE / same_r 真实诊断对比图。",
        "verdict": "EXTERNAL_BASELINE（证实 LA 主干在 6/6 背景全基因方向显著超越线性基线，同时披露 24h/72h RMSE 局部边界）",
        "preproc": "v8 Stage 1 主两库（144 组）+ v8 Stage 3 四新背景（180 组），严格仅使用训练/验证可见条件拟合。",
    },
    "TrackA-SoftVeto": {
        "title": "Track A · 静态 STRING v12 先验无污染软否决与事故对照",
        "short_name": "TrackA 无污染软否决 / 硬先验",
        "csv_name": "Clean-SoftVeto-ExtBio:clean_latent_anchor",
        "category": "v7 外部静态先验探索（双库 144 组 + 事故对照）",
        "scope_type": "formal_tracka",
        "position": "② 潜空间锚定插值（冻结 Base，无重训）",
        "backbone_preserved": "Clean 正式版完全冻结原版 Base 检查点参数，在潜空间对隐藏单靶编码执行静态先验锚定插值，最终仍由原版解码器产生预测（单独归类为外部静态先验，不混作无外部知识主干增益）。",
        "mechanism": (
            "基于冻结静态 STRING v12 蛋白互作图（`ExtBio`）或训练集对照共表达网络（`CtrlCoExp`，严格禁止使用测试集构造先验），"
            "为隐藏单靶构造邻域加权潜向量先验 `z_prior(A)`：\n"
            "- **`Clean-HardPrior-ExtBio`（`#hard-prior`）**：直接将隐藏靶点潜向量向 `z_prior(A)` 硬插值；\n"
            "- **`Clean-SoftVeto-ExtBio`（`#soft-veto`）**：利用可见单靶与组合一致性门控（SoftVeto）自动衰减或否决与可见表达规律矛盾的静态先验；\n"
            "- **`Legacy Full432`（`#legacy-accident`）**：早期重训版存在 `alpha=0` 前后向梯度失配事故，单列存档披露，绝不混入正式有效结果。"
        ),
        "added_params": "0（Clean 正式版基于冻结 Base 无新增可训练参数）",
        "inference_active": "是（推理期潜空间锚定插值）",
        "vuln_link": "[漏洞二 · 减法失效与零训练失败预警](../diagnostics/target-specificity.md)",
        "source_ref": "生物网络先验引导思路（STRING v12 蛋白互作图）＋ 本项目提出的可见一致性软否决门控（SoftVeto）。",
        "degradation_note": (
            "1) **严重双库反向**：`Clean-HardPrior-ExtBio` 在同免疫轴高度共线的 `GSE90063` 上达 +0.014609（胜公共均值 9→19/72），"
            "但在跨谱系分化转录因子 `GSE211862` 上严重失配暴跌 **`-0.066434`**（RMSE 恶化 +0.0550）；\n"
            "2) `Clean-SoftVeto-ExtBio` 成功将 GSE211862 负迁移止损至 `-0.002658`，但同步把 GSE90063 收益收窄至 `+0.004665`，未能实现双库双正；\n"
            "3) 早期 `Legacy Full432` 因 `alpha=0` 训练失配导致 GSE211862 暴跌 -0.1499 ~ -0.1738，已单列标定为实现事故对照。"
        ),
        "scatter_plot": "../plots/scatter_TrackA_SoftVeto.png",
        "curve_mode": "zero_retrain_diag",
        "curve_plots": ["../byloss/plots/diag_TrackA_SoftVeto.png"],
        "zero_retrain_reason": "Clean 正式版为冻结原版 Base 检查点的纯 CPU 潜空间锚定插值（无重训 epoch 损失曲线），改附 Clean 软否决/硬先验 vs Legacy 事故逐方向 ΔCosine 真实诊断图。",
        "verdict": "SPLIT_DUAL_BENCHMARK（静态先验双库反向；软否决可止损但无法双库双正）",
        "preproc": "v7 Track A AuditFix_CPU 主两库 24 方向 × 6 种子 = 144 组，静态 STRING v12 + `code==0` 训练集对照，0 禁用读取。",
    },
    "09": {
        "title": "09 中心化 Sinkhorn · Phase 1 收官（Batch 4A）",
        "short_name": "09 中心化 Sinkhorn",
        "csv_name": "09_CenteredSinkhorn",
        "category": "Phase 1 收官 4A（全量 144 组）",
        "scope_type": "formal_p1",
        "position": "⑥ 训练损失（批内中心化去偏 Sinkhorn 散度）",
        "backbone_preserved": "完全保留原版 LatentAdditive 双编码器、潜向量相加与原解码器结构，仅在训练损失中增加中心化 OT 分布项。",
        "mechanism": (
            "补齐上一版双库基准 Phase 1 十一项中的第 09 项。在批内对预测表达与真实表达分别去均值中心化后，"
            "计算去偏 Sinkhorn 散度（`S_ε(P̃, Q̃) = OT_ε(P̃, Q̃) - 0.5 OT_ε(P̃, P̃) - 0.5 OT_ε(Q̃, Q̃)`）作为辅助分布损失，"
            "试图在不破坏条件均值的前提下缓解批内方差坍缩。"
        ),
        "added_params": "0（仅训练损失改动，推理期零新增参数）",
        "inference_active": "否（仅训练损失生效，推理期网络结构同原版 Base）",
        "vuln_link": "[漏洞三 · 批内方差坍缩与条件残差流](../diagnostics/within-batch-variance.md)",
        "source_ref": "论文方法：Debiased Sinkhorn Divergence（Feydy et al., 2019）＋ 本项目批内中心化防均值偏移适配。",
        "degradation_note": (
            "1) **未打破方差坍缩**：两库批内方差比仍仅 `4.17e-7` 与 `5.12e-8`（0/72 组进入 `[0.5, 1.6]`）；\n"
            "2) **GSE90063 四项全退**：Cosine `-0.006411`（仅 2/12 方向上涨）、MMD `+0.009729`、RMSE `+0.001397`、胜公共均值由 9/72 降至 5/72；"
            "仅 GSE211862 Cosine 微升 `+0.005863` 而 MMD/RMSE/same_r 均退步。"
        ),
        "scatter_plot": "../plots/scatter_09.png",
        "curve_mode": "full_dual",
        "curve_plots": ["../byloss/plots/GSE90063_09.png", "../byloss/plots/GSE211862_09.png"],
        "verdict": "COMPLETED_NO_DUAL_GAIN（工程验收通过，但 GSE90063 四项全退且未缓解方差坍缩）",
        "preproc": "Phase 1 Batch 4A 全量 144 组（GSE90063 7 批等权 / GSE211862 单批，与同配对 Base 对齐）。",
    },
    "10": {
        "title": "10 纯 Monge Gap · Phase 1 收官（Batch 4B，固定 16 步门控未过）",
        "short_name": "10 纯 Monge Gap*",
        "csv_name": "10_PureMongeGap",
        "category": "Phase 1 收官 4B（全量 144 组 · 门控未通过）",
        "scope_type": "formal_p1",
        "position": "⑥ 训练损失（Monge Gap 传输正则）",
        "backbone_preserved": "完全保留原版 LatentAdditive 网络结构，仅在训练损失中引入固定 16 步迭代求解的 Monge Gap 正则项。",
        "mechanism": (
            "补齐上一版双库基准 Phase 1 十一项中的第 10 项。引入 Monge Gap 传输正则项（鼓励网络映射贴近最优传输 Monge 映射），"
            "在每个训练步执行固定 16 次 Sinkhorn 迭代估计运输代价与边缘误差。"
        ),
        "added_params": "0（仅训练损失改动，推理期零新增参数）",
        "inference_active": "否（仅训练损失生效）",
        "vuln_link": "[漏洞三 · 批内方差坍缩与条件残差流](../diagnostics/within-batch-variance.md)",
        "source_ref": "论文方法：Monge Gap（Uscidda & Cuturi, 2023）在 PerturBench LA 上的固定 16 步实现。",
        "degradation_note": (
            "1) **数值门控未通过（144/144 组边缘误差超限）**：固定 16 步迭代求解在全部 144 组均超出 `0.001` 边缘精度容差，最大边缘误差高达 **`0.348725`**；\n"
            "2) **验证损失剧烈回升与非法负表达**：双库 Cosine 大幅退步（`-0.010539` / `-0.030606`）、RMSE 恶化（`+0.010877` / `+0.003787`），"
            "GSE211862 出现 **1/72 组无效 logFC** 及 46,874 处负表达条目；方差比仅升至 `~3.5e-3`（0/72 达标）。\n"
            "严格遵循预注册规范保留原值，结论仅代表固定 16 步实现，不代表充分收敛的 Monge Gap 解。"
        ),
        "scatter_plot": "../plots/scatter_10.png",
        "curve_mode": "full_dual",
        "curve_plots": ["../byloss/plots/GSE90063_10.png", "../byloss/plots/GSE211862_10.png"],
        "verdict": "GATE_FAILED_MARGINAL_ERROR（固定 16 步 144/144 组边缘误差超限，双库 Cosine/RMSE 退步）",
        "preproc": "Phase 1 Batch 4B 全量 144 组（GSE90063 7 批等权 / GSE211862 单批，保留全部异常原值并单独报告有效 71/72 组严格口径）。",
    },

    # ==================== 24 V12 SCREENING-ONLY CANDIDATES ====================
    "M01": {
        "title": "M01（CIPHER_FDT）· Batch 1 CPU 零重训初筛候选",
        "short_name": "M01_CIPHER_FDT",
        "csv_name": "M01_CIPHER_FDT",
        "batch_id": "Batch1_CPU",
        "ref_arm": "Base",
        "category": "v12 Batch 1 初筛候选（纯 CPU 零重训）",
        "scope_type": "screening_only",
        "position": "⑤ 输出侧对照协方差谱滤波（零重训）",
        "backbone_preserved": "完全冻结原版 Base 检查点权重，对预测 Δ 向量执行基于对照协方差特征谱的维纳/涨落-耗散滤波，不改网络结构。",
        "mechanism": (
            "受统计物理涨落-耗散定理（FDT）启发，对每批训练对照细胞中心化矩阵做 SVD 提取主成分与特征值 `(U, λ)`，"
            "将原版预测变化量 `δ_base` 通过谱滤波器 `F_γ(δ) = U diag(λ / (λ + γ)) Uᵀ δ` 平滑降噪，"
            "按 `δ_new = (1 - w) δ_base + w F_γ(δ_base)` 插值并截断非负；"
            "网格搜索 `γ ∈ {1e-3..10}`, `w ∈ {0, 0.25, 0.5, 0.75, 1.0}` 仅在可见验证集选优（无增益则自动退回 `w=0`）。"
        ),
        "added_params": "0（纯 CPU 后处理滤波，仅 2 个验证选定标量超参 `γ*, w*`）",
        "inference_active": "是（推理期后处理滤波；`w=0` 时精确恢复原版 Base）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md) · 试图用对照协方差主轴抑制非物理噪声方向",
        "source_ref": "物理启发（涨落-耗散定理线性响应滤波）的项目 CPU 零重训快速筛查适配。",
        "degradation_note": (
            "在 GSE211862 全部 4 组中验证集未见正向收益而自动退回 `w*=0`（Δ=0）；"
            "在 GSE90063 上 2 组启用滤波反而拉低 Cosine（均值 -0.000726）并推高 RMSE（+0.001225），证实对照主轴滤波会削弱扰动特异方向分量。"
        ),
        "scatter_plot": "../plots/scatter_M01.png",
        "curve_mode": "zero_retrain_diag",
        "curve_plots": ["../byloss/plots/diag_M01.png"],
        "zero_retrain_reason": "纯 CPU 零训练方法（冻结 Base 检查点 + SVD 谱滤波网格选参），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `w*` 诊断图。",
        "verdict": "FAIL（仅初筛门控淘汰：GSE90063 微跌 -0.000726，GSE211862 零增益）",
        "preproc": "旧 4 折 × 2 种子门控（每库 2 折 × 2 种子 `[42, 314]` = 4 组，官方 `query_score + score_base` 口径）。",
    },
    "M02": {
        "title": "M02（GenePT_STRING_LOO_Alpha）· Batch 1 CPU 零重训初筛候选",
        "short_name": "M02_GenePT_STRING_LOO_Alpha",
        "csv_name": "M02_GenePT_STRING_LOO_Alpha",
        "batch_id": "Batch1_CPU",
        "ref_arm": "Base",
        "category": "v12 Batch 1 初筛候选（纯 CPU 零重训）",
        "scope_type": "screening_only",
        "position": "⑤ 输出侧 GenePT/STRING 留一先验插值（零重训）",
        "backbone_preserved": "完全冻结原版 Base 检查点，基于外部静态 GenePT 嵌入余弦与 STRING 互作分值对预测变化量做留一法（LOO）验证选参插值。",
        "mechanism": (
            "利用可见单靶效应向量与外部先验亲和度（候选来源：`GenePT`、`STRING`、`Fused`）构造隐藏靶点的先验表达变化方向 `δ_prior`，"
            "在可见单靶上做留一交叉验证（LOO）搜索最优 `(source, alpha ∈ [0, 0.5], sign ∈ {+1, -1})`，"
            "以 `δ_new = (1 - α) δ_base + α · sign · δ_prior` 融合预测。注意审计核查发现 GenePT 基因覆盖仅 9/10（`Stat3` 缺失，未做人工填补）。"
        ),
        "added_params": "0（纯 CPU 后处理融合）",
        "inference_active": "是（推理期后处理融合；`alpha=0` 时精确恢复原版 Base）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)（外部静态先验探索）",
        "source_ref": "论文外部知识来源：GenePT（Chen & Zou）基因嵌入 + STRING v12 静态蛋白互作图；本项目 LOO 自适应门控适配。",
        "degradation_note": (
            "在 GSE90063 上 LOO 自动收缩至 `alpha*=0`（Δ=0）；在 GSE211862 上启用先验反而导致 Cosine 显著下降 **`-0.007975`**（4 组中 `Ascl1` 与 `Pou5f1` 均负迁），"
            "再次印证静态文本/互作相似度在跨谱系分化转录因子上的结构性失配。"
        ),
        "scatter_plot": "../plots/scatter_M02.png",
        "curve_mode": "zero_retrain_diag",
        "curve_plots": ["../byloss/plots/diag_M02.png"],
        "zero_retrain_reason": "纯 CPU 零训练方法（冻结 Base + GenePT/STRING LOO 网格选参），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `alpha*/source` 诊断图。",
        "verdict": "FAIL（仅初筛门控淘汰：GSE90063 零增益，GSE211862 退步 -0.007975）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组；GenePT 覆盖 9/10，Stat3 缺失如实保留，0 禁用读取）。",
    },
    "M03": {
        "title": "M03（Zo1_KernelHead）· Batch 1 CPU 零重训初筛候选",
        "short_name": "M03_Zo1_KernelHead",
        "csv_name": "M03_Zo1_KernelHead",
        "batch_id": "Batch1_CPU",
        "ref_arm": "Base",
        "category": "v12 Batch 1 初筛候选（纯 CPU 零重训）",
        "scope_type": "screening_only",
        "position": "⑤ 输出侧低秩核岭残差修正头（零重训）",
        "backbone_preserved": "完全冻结原版 Base 检查点，在条件 GenePT 嵌入核空间拟合训练残差的低秩岭回归修正项叠加到原解码输出。",
        "mechanism": (
            "对每个可见条件计算原版预测的均值残差 `R_c = μ_true(c) - μ_base(c)`，做截断 SVD 得低秩残差 `R_low`（`rank ∈ {1, 2, 3}`）；"
            "以条件 GenePT 嵌入的非负余弦相似度构造核矩阵 `K`，通过核岭回归 `coeff = k_q (K + λI)⁺` 预测隐藏单靶残差修正 `r_hat = coeff · R_low`，"
            "按 `δ_new = δ_base + β · r_hat` 叠加（`rank, λ, β` 仅在可见单靶 LOO 验证集选优，增益 < 0.0005 则清零 `β=0`）。"
        ),
        "added_params": "0 主干参数（每折最多 6×2,000 低秩闭式核回归残差映射）",
        "inference_active": "是（推理期后处理残差叠加；`beta=0` 时精确恢复原版 Base）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)",
        "source_ref": "零样本核岭回归残差外推（Zo1 Kernel Head）的项目 CPU 零重训适配。",
        "degradation_note": (
            "单折仅 6 个可见条件支撑核回归外推，条件空间样本过稀导致 LOO 几乎全退回 `beta=0`（GSE211862 全零，GSE90063 均值 `-0.000133`、RMSE `+0.000041`），无有效信号。"
        ),
        "scatter_plot": "../plots/scatter_M03.png",
        "curve_mode": "zero_retrain_diag",
        "curve_plots": ["../byloss/plots/diag_M03.png"],
        "zero_retrain_reason": "纯 CPU 零训练方法（冻结 Base + 低秩核岭闭式求解），不存在 epoch 级训练/验证损失曲线，改附真实门控逐组 ΔCosine/ΔRMSE 与选定 `beta*` 诊断图。",
        "verdict": "FAIL（仅初筛门控淘汰：几乎零增益或微跌）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，官方 `query_score + score_base` 口径）。",
    },
    "M04": {
        "title": "M04（Meta_6to1_Episodic）· Batch 2 v2 GPU 初筛候选",
        "short_name": "M04_Meta_6to1_Episodic",
        "csv_name": "M04_Meta_6to1_Episodic",
        "batch_id": "Batch2_GPU_v2",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 2 v2 初筛候选（GPU 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 训练策略（6→1 模拟单靶零测一阶元学习）",
        "backbone_preserved": "完全保留原版 LatentAdditive 双编码器、潜向量相加与原解码器结构，仅在训练期每 4 步注入一次元学习梯度。",
        "mechanism": (
            "模拟单靶零测的“6 可见条件 → 1 留出可见单靶”一阶 FOMAML 训练：每 4 个训练步随机留出一个**训练可见单靶** `u`，"
            "在其余可见条件（support）上计算 MSE 内环一步更新 `θ' = θ - 3e-4 · ∇L_sup`，"
            "再在 `u`（query）上计算批内伪体 `log2FC` 余弦损失 `L_meta`，将其一阶梯度 `g_meta` 按主梯度范数的 10% 自适应缩放后与主梯度合成更新。"
        ),
        "added_params": "0（无新增网络参数）",
        "inference_active": "否（仅训练期元梯度更新）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)（试图直接优化 6→1 泛化目标）",
        "source_ref": "论文思路：First-Order MAML / Episodic Meta-Learning（Finn et al., 2017）针对单靶零测任务的项目适配。",
        "degradation_note": (
            "Batch 2 首版曾因 3 epoch 欠拟合整批废弃；完全收敛版 v2（`patience=15`, max 200 epochs）下，M04 在两库均负于同口径 `Base_Fresh`（GSE90063 `-0.001608`，GSE211862 `-0.017584`），"
            "原因在于每折仅 2 个可见单靶可作 query，元任务多样性严重不足导致对可见单靶过拟合。"
        ),
        "scatter_plot": "../plots/scatter_M04.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M04.png"],
        "verdict": "FAIL（Batch 2 v2 初筛淘汰：双库均负于 Base_Fresh）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，同起点配对 `Base_Fresh`，同步记录 `Base_Sealed` 对照）。",
    },
    "M05": {
        "title": "M05（PB_LogFC_Align）· Batch 2 v2 GPU 初筛候选",
        "short_name": "M05_PB_LogFC_Align",
        "csv_name": "M05_PB_LogFC_Align",
        "batch_id": "Batch2_GPU_v2",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 2 v2 初筛候选（GPU 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 训练损失（批内伪体 log2FC 余弦＋SmoothL1 对齐）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，仅在训练损失中增加批内伪体 `log2FC` 方向与幅度对齐辅助项。",
        "mechanism": (
            "在每个 mini-batch 内按 `(batch, condition)` 分组聚合预测均值与真实均值，计算伪体 `log2((μ + 0.1)/(μ_ctrl + 0.1))`，"
            "施加 `L_aux = (1 - cos(l_pred, l_true)) + 0.5 · SmoothL1(l_pred, l_true; β=0.1)`；"
            "梯度经范数匹配缩放（`aux_grad_ratio ∈ [0.05, 0.20]`，目标 10%）后并入主 MSE 梯度。"
        ),
        "added_params": "0（仅训练损失改动）",
        "inference_active": "否（仅训练损失生效）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)（直接对齐评测指标 Cosine logFC）",
        "source_ref": "面向评测指标 `Cosine logFC` 的伪体直接对齐损失（项目原创辅助损失适配）。",
        "degradation_note": (
            "v2 完全收敛版在双库均大幅负于 `Base_Fresh`（GSE90063 `-0.008674`，GSE211862 `-0.032425`）。"
            "小批量（每组 ≤32 细胞）伪体均值方差高，直接对高噪声小批量 `log2FC` 求余弦梯度会干扰单细胞重构收敛。"
        ),
        "scatter_plot": "../plots/scatter_M05.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M05.png"],
        "verdict": "FAIL（Batch 2 v2 初筛淘汰：双库显著退步）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Fresh` 与 `Base_Sealed`）。",
    },
    "M06": {
        "title": "M06（GLS_CondBalance）· Batch 2 v2 GPU 初筛候选",
        "short_name": "M06_GLS_CondBalance",
        "csv_name": "M06_GLS_CondBalance",
        "batch_id": "Batch2_GPU_v2",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 2 v2 初筛候选（GPU 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 训练损失（条件样本量反平方根重加权）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，仅对逐样本 MSE 施加条件逆平方根权重。",
        "mechanism": (
            "针对不同扰动条件细胞数不均衡问题，为每个训练条件 `c` 赋予逆平方根权重 `w_c ∝ N_c^(-1/2)`（均值归一化为 1），"
            "以加权主损失 `L = mean(w_{c_i} · ||y_hat_i - y_i||_2^2)` 替代等样本权重 MSE，防止大样本条件主导优化。"
        ),
        "added_params": "0（仅样本加权损失）",
        "inference_active": "否（仅训练期损失加权）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)（缓解条件细胞数不均衡偏差）",
        "source_ref": "广义最小二乘（GLS）/ 条件类别均衡重加权的项目适配。",
        "degradation_note": (
            "双库均负于 `Base_Fresh`（GSE90063 `-0.020060`，GSE211862 `-0.009351`），RMSE 双库恶化（`+0.0045` / `+0.0042`）。"
            "上调稀有低信噪比条件权重放大了训练噪声，反而损害组合分解精度。"
        ),
        "scatter_plot": "../plots/scatter_M06.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M06.png"],
        "verdict": "FAIL（Batch 2 v2 初筛淘汰：GSE90063 退步 -0.0201，GSE211862 退步 -0.0094）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Fresh` 与 `Base_Sealed`）。",
    },
    "M07": {
        "title": "M07（Algebraic_Closure）· Batch 2 v2 GPU 初筛候选",
        "short_name": "M07_Algebraic_Closure",
        "csv_name": "M07_Algebraic_Closure",
        "batch_id": "Batch2_GPU_v2",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 2 v2 初筛候选（GPU 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 训练损失（三条减法路径代数闭合一致性正则）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，仅在训练期对全部 8 个组合码的输出施加代数闭合一致性辅助损失。",
        "mechanism": (
            "在每步抽样 32 个对照细胞前向全部 8 个扰动码，计算三条推演隐藏单靶的减法路径："
            "`p_1 = δ(AB) - δ(B)`、`p_2 = δ(AC) - δ(C)`、`p_3 = δ(ABC) - δ(BC)` 及其均值 `p_m`，"
            "施加余弦一致性损失使 `p_1, p_2, p_3` 与 `δ(A)` 向 `p_m.detach()` 对齐，并附加可见对 `BC` 闭合项（梯度范数缩放至主梯度 10%）。"
        ),
        "added_params": "0（仅训练正则项）",
        "inference_active": "否（仅训练损失生效）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)（试图强制解码器输出满足线性减法闭合）",
        "source_ref": "项目原创代数闭合自洽假设（用输出空间减法一致性约束隐藏靶点）。",
        "degradation_note": (
            "**严重退化**：双库 Cosine 暴跌 **`-0.192900`** 与 **`-0.241952`**，RMSE 恶化 `+0.0561` / `+0.0599`。"
            "在存在真实非线性上位交互与 log 表达截断的基因空间强制严格线性减法闭合，严重扭曲了解码器表示并引发自洽坍缩。"
        ),
        "scatter_plot": "../plots/scatter_M07.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M07.png"],
        "verdict": "FAIL（Batch 2 v2 严重退化淘汰：-0.1929 / -0.2420）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Fresh` 与 `Base_Sealed`）。",
    },
    "M08": {
        "title": "M08（DRIFT_SplitCell）· Batch 3 GPU 初筛候选",
        "short_name": "M08_DRIFT_SplitCell",
        "csv_name": "M08_DRIFT_SplitCell",
        "batch_id": "Batch3_GPU",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 3 初筛候选（GPU 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "③ 潜空间分区相加（前 16 维细胞不变＋后 16 维扰动相加）",
        "backbone_preserved": "保留原版双编码器与原解码器参数量与形状，仅在③潜空间相加处将 32 维拆分：前 16 维保持对照细胞固有状态 `z_cell[:16]`，仅在后 16 维执行 `z_cell[16:] + z_pert[16:]`。",
        "mechanism": (
            "受状态-扰动解耦思想启发：前向路径 `z = concat([z_cell[:16], z_cell[16:] + z_pert[16:]])` 进入原解码器；"
            "同时施加不变性辅助损失 `L_split = ||mean(z_y[:16]) - mean(z_x[:16])||_2^2` 约束前 16 维跨扰动不变（梯度缩放至主梯度 10%）。"
        ),
        "added_params": "0（原版 32 维潜向量内部通道切分，无新增参数）",
        "inference_active": "是（推理期前向潜空间仅后 16 维叠加扰动）",
        "vuln_link": "[漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md) · [漏洞二 · 减法失效](../diagnostics/target-specificity.md)",
        "source_ref": "细胞内源状态与扰动响应子空间解耦（Split-Latent）的项目结构适配。",
        "degradation_note": (
            "虽相对同批重训 `Base_Fresh` 略涨（+0.0053 / +0.0121），但在 GSE90063 上仍显著低于封存基线 `Base_Sealed`（`-0.013906`），未达到晋级门控线；"
            "强行将扰动容量减半至 16 维限制了复杂多靶组合表达。"
        ),
        "scatter_plot": "../plots/scatter_M08.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M08.png"],
        "verdict": "FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0139）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Fresh` 与 `Base_Sealed`）。",
    },
    "M09": {
        "title": "M09（ZeroAnchor_DeltaDec）· Batch 3 GPU 初筛候选",
        "short_name": "M09_ZeroAnchor_DeltaDec",
        "csv_name": "M09_ZeroAnchor_DeltaDec",
        "batch_id": "Batch3_GPU",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 3 初筛候选（GPU 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "④＋⑥ 零扰动锚定重构与稀疏差分正则",
        "backbone_preserved": "完全保留原版双编码器、潜向量相加与原解码器，在训练期显式锚定 `dose=0` 自重构并对差分 `yp - y0` 施加稀疏约束。",
        "mechanism": (
            "前向显式分解为 `y_0 = f(x, 0)` 与 `δ = f(x, c) - y_0`（数学等价于 `y_0 + (y_p - y_0)`）；"
            "训练期附加零锚定与稀疏差分正则 `L_aux = 0.25 ||y_0 - x||_2^2 + 0.05 ||y_p - y_0||_1`（梯度缩放至主梯度 10%），"
            "鼓励无扰动恒等映射与稀疏扰动响应。"
        ),
        "added_params": "0（无新增网络参数）",
        "inference_active": "否（推理期输出与原前向 `f(x, c)` 数值等价，仅影响训练权重）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)（零点漂移与背景噪声抑制）",
        "source_ref": "零扰动恒等锚定 + L1 稀疏扰动差分（Delta-Anchored Decoder）的项目适配。",
        "degradation_note": (
            "在 GSE211862 相对 `Base_Fresh` 有 +0.0231 增益但 RMSE 恶化（+0.0028），在 GSE90063 上低于封存基线 `Base_Sealed` `-0.014652`，未能通过门控。"
        ),
        "scatter_plot": "../plots/scatter_M09.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M09.png"],
        "verdict": "FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0147）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Fresh` 与 `Base_Sealed`）。",
    },
    "M10": {
        "title": "M10（Sinkhorn_OT_Pairing）· Batch 3 GPU 初筛候选",
        "short_name": "M10_Sinkhorn_OT_Pairing",
        "csv_name": "M10_Sinkhorn_OT_Pairing",
        "batch_id": "Batch3_GPU",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 3 初筛候选（GPU 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "① 训练数据配对（Sinkhorn 最优传输对照-扰动细胞配对）",
        "backbone_preserved": "完全保留原版 LatentAdditive 网络结构与损失，仅将随机对照细胞配对替换为批内 25 步 Sinkhorn OT 最小代价配对。",
        "mechanism": (
            "在训练期为每组 32 个扰动细胞从同批对照池抽样 `k ≤ 256` 个对照细胞，计算欧氏代价矩阵 `C_ij = ||x_c - y||_2^2 / 2000`，"
            "以熵正则 `ε = max(0.05, 0.5 · median(C))` 运行 25 步 Sinkhorn 耦合，按每列最大传输概率选取最优配对对照细胞（审计记录 OT 传输代价平均降低 `6.85%`）。"
        ),
        "added_params": "0（仅训练数据配对采样策略改动）",
        "inference_active": "否（仅训练期配对策略生效）",
        "vuln_link": "[漏洞三 · 方差坍缩](../diagnostics/within-batch-variance.md) · 试图用 OT 配对减少对照-扰动随机配对噪声",
        "source_ref": "论文思路：Mini-batch Optimal Transport Coupling（Tong et al. / CellOT 细胞配对思想）的项目训练采样适配。",
        "degradation_note": (
            "双库均负于 `Base_Fresh`（GSE90063 `-0.000191`，GSE211862 `-0.044749`），GSE211862 RMSE 大幅恶化 `+0.0159`。"
            "OT 按距离最近配对强行缩短了对照到扰动的表达位移，反而引入了选择偏置、系统低估真实扰动幅度。"
        ),
        "scatter_plot": "../plots/scatter_M10.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M10.png"],
        "verdict": "FAIL（Batch 3 初筛淘汰：双库均负，GSE211862 退步 -0.0447）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，OT 代价实测降幅 6.85%，配对 `Base_Fresh` 与 `Base_Sealed`）。",
    },
    "M11": {
        "title": "M11（Muon_Spectral）· Batch 3 GPU 初筛晋级候选",
        "short_name": "M11_Muon_Spectral",
        "csv_name": "M11_Muon_Spectral",
        "batch_id": "Batch3_GPU",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 3 初筛候选（晋级 Batch 4 复核）",
        "scope_type": "screening_only",
        "position": "⑥ 优化器（全部 2D 权重矩阵应用 Muon 正交更新）",
        "backbone_preserved": "完全保留原版 LatentAdditive 网络结构，仅对全部 2D 线性权重矩阵（总计 `623,232` 参数）改用 Muon 优化器。",
        "mechanism": (
            "将网络中全部 2D 线性层权重（`gene_encoder`、`pert_encoder`、`decoder` 共 623,232 维 2D 参数）交由 Muon 更新："
            "Nesterov 动量 `μ=0.95`，5 步 Newton-Schulz 正交化，`lr = 1e-3 × sqrt(max(m,n)/min(m,n))`，`wd=1e-4`；"
            "非 2D 参数（偏置等）保留 Adam (`lr=3e-4`)。"
        ),
        "added_params": "0（无新增模型参数；Muon 管理 623,232 个原版 2D 权重）",
        "inference_active": "否（仅优化器更新规则改变最终权重）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（优化器探索线起点）",
        "source_ref": "论文/社区方法：Muon 正交谱优化器（Jordan et al., 2024）。",
        "degradation_note": (
            "在 Batch 3 旧 4 折中相对 `Base_Fresh` 大涨（+0.0130 / +0.0556）而晋级 Batch 4 官方基线对齐复核；"
            "但此时尚未与官方 `fit.py` 训练循环严格对齐，后续 Batch 4 v2 分层拆解与 Stage 3 全量 144 组（见 [M11e](M11e.md)）证实 Muon 线在全量上并不能超越封存基线。"
        ),
        "scatter_plot": "../plots/scatter_M11.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M11.png"],
        "verdict": "ADVANCE_TO_B4（Batch 3 初筛通过并进入 Batch 4 官方对齐拆分；后续全量线 M11e 证伪）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Fresh` 与 `Base_Sealed`）。",
    },
    "M12": {
        "title": "M12（ASAM_SWA）· Batch 3 GPU 初筛候选",
        "short_name": "M12_ASAM_SWA",
        "csv_name": "M12_ASAM_SWA",
        "batch_id": "Batch3_GPU",
        "ref_arm": "Base_Fresh",
        "category": "v12 Batch 3 初筛候选（GPU 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 优化器与权重平均（自适应锐度最小化 ASAM ＋ Top-5 SWA）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，仅在训练期叠加 ASAM 权重扰动对抗步与 Top-5 验证快照 SWA 平均。",
        "mechanism": (
            "每步在参数空间按权重尺度自适应扰动 `ε_p = ρ · (|p| + η) · g / ||g||` 执行 ASAM 最坏邻域梯度计算后回退更新，"
            "并在训练全程保留验证集最优的最多 5 个间隔 ≥2 epoch 的模型快照；训练结束后对 5 个快照做等权平均（SWA），"
            "仅当 SWA 验证 MSE 优于单点最佳时才采纳。"
        ),
        "added_params": "0（无新增模型参数）",
        "inference_active": "否（仅训练优化与快照平均）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（平坦极小值泛化探索）",
        "source_ref": "论文方法：ASAM（Kwon et al., ICML 2021）＋ SWA（Izmailov et al., UAI 2018）。",
        "degradation_note": (
            "在 GSE211862 上相对 `Base_Fresh` 有 +0.0402 增益但 RMSE 恶化（+0.0028）；在 GSE90063 上仍低于封存基线 `Base_Sealed` `-0.015512`，未能过线。"
        ),
        "scatter_plot": "../plots/scatter_M12.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M12.png"],
        "verdict": "FAIL（Batch 3 初筛淘汰：GSE90063 低于 Base_Sealed -0.0155）",
        "preproc": "旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Fresh` 与 `Base_Sealed`）。",
    },
    "M11a": {
        "title": "M11a（Muon_DecEncOnly）· Batch 4 v2 官方对齐初筛候选",
        "short_name": "M11a_Muon_DecEncOnly",
        "csv_name": "M11a_Muon_DecEncOnly",
        "batch_id": "Batch4_v2_Clean",
        "ref_arm": "Base_Official",
        "category": "v12 Batch 4 v2 初筛候选（官方对齐 4 折×2 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 优化器（基因编码器＋解码器 2D 参数用 Muon，扰动编码器用 Adam）",
        "backbone_preserved": "完全保留原版 LatentAdditive 网络结构，仅对 `gene_encoder` 与 `decoder` 的 2D 权重启用官方对齐公式 Muon。",
        "mechanism": (
            "在修正后的 Batch 4 v2 官方 `fit.py` 调度（`max_epochs=500, patience=50`）下，"
            "将 `gene_encoder` 和 `decoder` 的 2D 权重矩阵交由 Muon 更新（`lr = 3e-4 × 0.2 × sqrt(max(m, n))`，5 步 Newton-Schulz，`μ=0.95, wd=1e-4`），"
            "同时保护低维 3→128 的 `pert_encoder` 继续使用原版 Adam。"
        ),
        "added_params": "0（无新增模型参数）",
        "inference_active": "否（仅优化器分层改动）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（Muon 分层消融）",
        "source_ref": "Muon 优化器分层消融（源自 Batch 3 M11 晋级后的 Batch 4 v2 干净对齐实验）。",
        "degradation_note": (
            "虽然在均值上高于存在重训偏移的 `Base_Official`（+0.0279 / +0.0306），但在 GSE90063 相对封存基线 `Base_Sealed` 仅 `1/4` 组胜出，未通过 Batch 4 v2 胜率门控而淘汰。"
        ),
        "scatter_plot": "../plots/scatter_M11a.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M11a.png"],
        "verdict": "FAIL（Batch 4 v2 淘汰：GSE90063 胜率仅 1/4）",
        "preproc": "Batch 4 v2 官方调度旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Official` 与 `Base_Sealed`）。",
    },
    "M11c": {
        "title": "M11c（Muon_SWA）· Batch 4 v2 官方对齐初筛候选",
        "short_name": "M11c_Muon_SWA",
        "csv_name": "M11c_Muon_SWA",
        "batch_id": "Batch4_v2_Clean",
        "ref_arm": "Base_Official",
        "category": "v12 Batch 4 v2 初筛候选（旧门控过线、未优先送全量）",
        "scope_type": "screening_only",
        "position": "⑥ 优化器与权重平均（GeneEnc+Dec Muon ＋ Top-5 SWA）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，结合 `M11a` 的 Muon 分层与 Top-5 验证快照 SWA 平均。",
        "mechanism": (
            "在 `M11a`（`gene_encoder + decoder` 2D 权重 Muon，`lr = 3e-4 × 0.2 × sqrt(max(m, n))`）基础上，"
            "每隔 ≥3 个 epoch 收集验证集最优的 Top-5 快照，训练结束做等权权重平均（SWA）并在验证集严格门控择优。"
        ),
        "added_params": "0（无新增模型参数）",
        "inference_active": "否（仅优化器与快照平均）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（Muon+SWA 探索）",
        "source_ref": "Muon 优化器 + SWA（Izmailov et al., 2018）在 Batch 4 v2 官方调度上的组合适配。",
        "degradation_note": (
            "在旧 4 折门控中相对 `Base_Official` 通过（+0.0250 / +0.0566），但关键偏差在于 `Base_Official` 在 GSE90063 落后 `Base_Sealed` 达 `-0.0181`；"
            "同批次更简洁的 `M11e` 被送入 Stage 3 全量 144 组后在双库全线证伪（FAIL_GATE），故 Muon 线整体终止、漏斗升级为 8 折硬门控。"
        ),
        "scatter_plot": "../plots/scatter_M11c.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_M11c.png"],
        "verdict": "PASS_OLD_GATE（仅旧 4 折过线；因同线 M11e 全量证伪与重训基线偏移，未送全量）",
        "preproc": "Batch 4 v2 官方调度旧 4 折 × 2 种子门控（每库 4 组，配对 `Base_Official` 与 `Base_Sealed`）。",
    },
    "N01": {
        "title": "N01（GEARS_GraphProp）· Batch 5 v2 硬门控初筛候选",
        "short_name": "N01_GEARS_GraphProp",
        "csv_name": "N01_GEARS_GraphProp",
        "batch_id": "Batch5_Hard8_v2",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 5 v2 硬门控候选（8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "② 扰动编码（潜空间 GenePT+STRING 图传播残差分支）",
        "backbone_preserved": "保留原版双编码器、潜向量相加与原解码器，在 `pert_encoder` 输出处叠加零初始化的 3×3 静态图传播残差分支（`switch=0` 精确恢复原版）。",
        "mechanism": (
            "受 GEARS 扰动共表达/先验图传播启发：基于静态 GenePT 余弦非负亲和度与静态 STRING 靶点间互作构造 3×3 行归一化邻接矩阵 `A`，"
            "定义零初始化可学习矩阵 `W_prop ∈ R^(32×32)`，在前向路径中计算单靶差分基底 `e_0 = pert_enc(I_3) - pert_enc(0)`，"
            "将图传播残差 `u ← u + dose @ ((A - I) @ e_0 @ W_prop)` 注入潜向量 `u` 后再与 `z_gene` 相加解码。"
        ),
        "added_params": "1,024（`gears_prop`: 32×32 零初始化可训练投影矩阵，外加 9 元固定邻接 buffer）",
        "inference_active": "是（主干前向路径内生效；关闭 `gears_prop` 恢复原版）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)（试图借静态基因图传播迁移单靶潜表示）",
        "source_ref": "论文思路：GEARS（Roohani et al., Nature Biotechnology 2024）扰动图传播机制在 3-靶面板上的零初始化残差适配。",
        "degradation_note": (
            "在 8 折 × 3 种子硬门控中，GSE90063 几乎持平（`-0.000135`），但在跨谱系分化库 `GSE211862` 上暴跌 **`-0.080493`**（RMSE 恶化 `+0.0110`），"
            "证实跨谱系转录因子间强行共享图传播反而污染独立分化轴。"
        ),
        "scatter_plot": "../plots/scatter_N01.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N01.png"],
        "verdict": "FAIL（Batch 5 v2 硬门控淘汰：GSE211862 暴跌 -0.0805）",
        "preproc": "硬门控 8 折（双库最难 8 折）× 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，直连配对 `Base_Sealed`。",
    },
    "N02": {
        "title": "N02（PertMix_Hypercube）· Batch 5 v2 硬门控初筛候选",
        "short_name": "N02_PertMix_Hypercube",
        "csv_name": "N02_PertMix_Hypercube",
        "batch_id": "Batch5_Hard8_v2",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 5 v2 硬门控候选（8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "①＋⑥ 批内扰动超立方体 Mixup 数据增强",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，仅在训练期以 25% 概率对同批细胞、连续扰动剂量向量和目标表达执行 Beta(0.4, 0.4) 凸组合 Mixup。",
        "mechanism": (
            "为缓解离散 `{0,1}³` 超立方体顶点采样稀疏（仅 7/8 顶点可见），训练期以 25% 概率采样 `λ ~ Beta(0.4, 0.4)`，"
            "在当前 mini-batch 内构造混合样本 `(x_mix, dose_mix, y_mix) = λ(x, d, y) + (1-λ)(x_π, d_π, y_π)` 进行前向与 MSE 训练。"
        ),
        "added_params": "0（纯训练期数据增强）",
        "inference_active": "否（仅训练期数据增强）",
        "vuln_link": "[漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（试图通过连续超立方体插值增强组合泛化）",
        "source_ref": "论文思路：Mixup（Zhang et al., ICLR 2018）在连续扰动剂量超立方体上的项目适配。",
        "degradation_note": (
            "在硬门控中双库全负（GSE90063 `-0.001101`，GSE211862 `-0.035653`，RMSE 恶化 `+0.0163`）。"
            "原因与漏洞一呼应：原版 `pert_encoder` 含无仿射 LayerNorm，会把混合剂量 `λ d_1 + (1-λ) d_2` 重新投影回定长球面，破坏线性插值语义；同时基因表达空间凸组合本身违背生物非线性。"
        ),
        "scatter_plot": "../plots/scatter_N02.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N02.png"],
        "verdict": "FAIL（Batch 5 v2 硬门控淘汰：双库均负，GSE211862 -0.0357）",
        "preproc": "硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，直连配对 `Base_Sealed`。",
    },
    "N03": {
        "title": "N03（CosineLR_EMA）· Batch 5 v2 硬门控初筛候选",
        "short_name": "N03_CosineLR_EMA",
        "csv_name": "N03_CosineLR_EMA",
        "batch_id": "Batch5_Hard8_v2",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 5 v2 硬门控候选（8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 学习率调度与轮级 EMA（CosineAnnealingLR ＋ Epoch-EMA）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，仅增加余弦退火学习率调度与轮级 EMA。",
        "mechanism": (
            "在 `max_epochs=200, patience=15` 预算下对 Adam 施加 `CosineAnnealingLR(T_max=200, eta_min=3e-5)`，"
            "前 5 轮热身后以轮级（每 epoch 一次）固定衰减 `decay=0.995` 更新 EMA 权重并用于验证选轮。"
        ),
        "added_params": "0（仅学习率调度与轮级 EMA）",
        "inference_active": "否（仅影响训练权重轨迹）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（优化轨迹稳定探索；促成后续改用步级 StepEMA）",
        "source_ref": "经典余弦学习率退火（Loshchilov & Hutter）＋ 轮级 EMA 的项目适配。",
        "degradation_note": (
            "双库大幅退步（GSE90063 `-0.051251`，GSE211862 `-0.175923`，RMSE 恶化 `+0.0319` / `+0.1064`）。"
            "关键归因：每 epoch 仅更新一次且 `decay=0.995` 导致 EMA 严重滞后于早期低质权重（200 轮仅相当于有效混合极浅），"
            "直接启发了 Batch 6 的 `N06_StepEMA_FitPy` 改为**步级更新 + 渐进衰减 `min(0.995, (1+t)/(10+t))` + 满 500 轮/`patience=50` 官方预算**。"
        ),
        "scatter_plot": "../plots/scatter_N03.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N03.png"],
        "verdict": "FAIL（Batch 5 v2 硬门控淘汰：轮级 0.995 EMA 滞后与早停欠拟合导致双库暴跌）",
        "preproc": "硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，直连配对 `Base_Sealed`。",
    },
    "N04": {
        "title": "N04（SafeDecMuon_EMA）· Batch 5 v2 硬门控初筛候选",
        "short_name": "N04_SafeDecMuon_EMA",
        "csv_name": "N04_SafeDecMuon_EMA",
        "batch_id": "Batch5_Hard8_v2",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 5 v2 硬门控候选（8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 优化器与轮级 EMA（保守 lr 解码器 Muon ＋ Epoch-EMA）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，仅对解码器 2D 参数使用 1/4 学习率缩减版 Muon 并叠加轮级 EMA。",
        "mechanism": (
            "针对 `M11e` Stage 3 全量失败后尝试保守版 Muon：仅对 `decoder` 2D 权重施加 `lr = 3e-4 × 0.05 × sqrt(max(m, n))` 的 Muon 更新"
            "（为 `M11e` 系数 0.2 的四分之一），叠加第 5 轮初始化的轮级 `decay=0.99` EMA。"
        ),
        "added_params": "0（无新增模型参数）",
        "inference_active": "否（仅优化器与轮级 EMA）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（Muon 优化器最后一次抢救验证）",
        "source_ref": "Muon 保守步长 + 轮级 EMA 的项目消融适配。",
        "degradation_note": (
            "**灾难性退步**：双库暴跌至 `0.2816`（`-0.3592`）与 `-0.0870`（`-0.6718`），RMSE 飙升至 `0.3213` / `0.6979`，全部 24 组跑到 200 轮上限仍严重发散/欠拟合。"
            "至此彻底关闭 Muon 探索线。"
        ),
        "scatter_plot": "../plots/scatter_N04.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N04.png"],
        "verdict": "FAIL（Batch 5 v2 严重发散淘汰：-0.3592 / -0.6718，彻底终止 Muon 线）",
        "preproc": "硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，直连配对 `Base_Sealed`。",
    },
    "N05": {
        "title": "N05（ZeroOrigin_PertCenter）· Batch 6 硬门控初筛候选",
        "short_name": "N05_ZeroOrigin_PertCenter",
        "csv_name": "N05_ZeroOrigin_PertCenter",
        "batch_id": "Batch6_Hard8",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 6 硬门控候选（8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "② 扰动编码输出零点中心化（`u - pert_enc(0)`）",
        "backbone_preserved": "完全保留原版双编码器、潜向量相加与原解码器，仅在 `pert_encoder` 输出后减去零剂量编码 `pert_encoder(0)`，保证无扰动时严格 `u(0) = 0`。",
        "mechanism": (
            "在前向路径内计算 `u = pert_encoder(dose) - pert_encoder(0)` 后再执行 `z_gene + u` 解码，"
            "消除 `pert_encoder` 偏置与 LayerNorm 在零剂量点引入的非零常数漂移，同时保留两层 LayerNorm 与官方 `fit.py` 训练预算（`max_epochs=500, patience=50`）。"
        ),
        "added_params": "0（无新增参数，仅前向多一次常数向量 `pert_encoder(0)` 减法）",
        "inference_active": "是（推理期主干前向路径内直接生效）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（零点对齐探索）",
        "source_ref": "项目原创假设：强制扰动编码器满足 `f_pert(0) = 0` 原点边界条件。",
        "degradation_note": (
            "双库分裂：在 GSE211862 上 Cosine 上涨 `+0.016463`（但 RMSE 反而恶化 `+0.004309`），"
            "而在 GSE90063 上退步 `-0.001719` 且 RMSE 微升 `+0.000528`；因仍保留两层无仿射 LayerNorm，并未解决 1/2/3 靶球面缩放瓶颈。"
        ),
        "scatter_plot": "../plots/scatter_N05.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N05.png"],
        "verdict": "FAIL（Batch 6 硬门控淘汰：GSE90063 负值且双库 RMSE 恶化）",
        "preproc": "硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，官方 `fit.py` 同口径 `max_epochs=500, patience=50`。",
    },
    "N07": {
        "title": "N07（CleanPert_AdamW）· Batch 6 硬门控初筛候选",
        "short_name": "N07_CleanPert_AdamW",
        "csv_name": "N07_CleanPert_AdamW",
        "batch_id": "Batch6_Hard8",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 6 硬门控候选（8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "②＋⑥ 关闭扰动编码器 Dropout ＋ AdamW 解耦权重衰减",
        "backbone_preserved": "完全保留原版双编码器、潜向量相加与原解码器，仅将 `pert_encoder` 内部 `Dropout` 概率设为 `0.0` 并将优化器换为 `AdamW(lr=3e-4, wd=1e-3)`。",
        "mechanism": (
            "假设低维 3-bit 扰动编码器内施加 `dropout=0.1` 会随机抹除关键组合特征，故将 `pert_encoder` 所有 `nn.Dropout` 置零，"
            "同时将全网络优化器由 `Adam(wd=1e-8)` 改为 `AdamW(lr=3e-4, wd=1e-3)` 以增强解耦 L2 正则化。"
        ),
        "added_params": "0（无新增模型参数）",
        "inference_active": "否（`Dropout` 本身仅在训练期启用；仅影响训练后权重）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（扰动编码器内部组件排查）",
        "source_ref": "AdamW（Loshchilov & Hutter, ICLR 2019）＋ `pert_encoder` 去 Dropout 项目排查假设。",
        "degradation_note": (
            "双库全负（GSE90063 `-0.002598`，GSE211862 `-0.039591`，GSE211862 RMSE 恶化 `+0.0157`）。"
            "`wd=1e-3` 对 PerturBench 紧凑 MLP 过强，抑制了真实扰动幅度学习。"
        ),
        "scatter_plot": "../plots/scatter_N07.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N07.png"],
        "verdict": "FAIL（Batch 6 硬门控淘汰：双库均负，GSE211862 -0.0396）",
        "preproc": "硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，官方 `fit.py` 同口径 `max_epochs=500, patience=50`。",
    },
    "N08": {
        "title": "N08（PseudoHuber_Recon）· Batch 6 硬门控初筛候选",
        "short_name": "N08_PseudoHuber_Recon",
        "csv_name": "N08_PseudoHuber_Recon",
        "batch_id": "Batch6_Hard8",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 6 硬门控候选（8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "⑥ 训练损失（鲁棒 Pseudo-Huber 重构损失）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，仅将逐基因平方误差替换为平滑鲁棒 Pseudo-Huber 损失。",
        "mechanism": (
            "用光滑 Pseudo-Huber 损失 `L(r) = sum_g [ 2 δ² (sqrt(1 + (r_g / δ)²) - 1) ]`（`δ = 2.0`）替代原版 MSE，"
            "试图压制高表达离群细胞对梯度方向的支配、改善 2,000 基因整体方向相关性。"
        ),
        "added_params": "0（仅训练损失改动）",
        "inference_active": "否（仅训练损失生效）",
        "vuln_link": "[漏洞二 · 减法失效](../diagnostics/target-specificity.md)（抑制离群高表达基因主导梯度）",
        "source_ref": "鲁棒回归 Pseudo-Huber 损失（Charbonnier / Barron）的项目适配。",
        "degradation_note": (
            "双库大幅退步（GSE90063 `-0.052265`，GSE211862 `-0.084310`，RMSE 同步恶化 `+0.0071` / `+0.0059`）。"
            "Pseudo-Huber 压低了大幅响应核心靶基因的梯度权重，反而削弱了最具生物学特异性的强变化基因拟合，导致条件均值偏移。"
        ),
        "scatter_plot": "../plots/scatter_N08.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N08.png"],
        "verdict": "FAIL（Batch 6 硬门控淘汰：双库大幅退步 -0.0523 / -0.0843）",
        "preproc": "硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，官方 `fit.py` 同口径 `max_epochs=500, patience=50`。",
    },
    "N10": {
        "title": "N10（ScheduleFree_Adam）· Batch 7 实现事故归档（INCIDENT_ZERO_GRAD_BUG）",
        "short_name": "N10_ScheduleFree_Adam*",
        "csv_name": "N10_ScheduleFree_Adam",
        "batch_id": "Batch7_StepEMA_Plus",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 7 实现事故归档（非方法学术评价）",
        "scope_type": "screening_only",
        "position": "⑥ 优化器（Schedule-Free Adam，本轮存在漏清梯度实现缺陷）",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构，计划以 Schedule-Free Adam 替代 `Adam + StepEMA`。",
        "mechanism": (
            "**设计意图**：维护插值序列 `(x_t, z_t, y_t)`（`y_t = (1 - β) z_t + β x_t`，`β=0.9`），"
            "在 `y_t` 处计算梯度更新 `z_t` 并按 `lr_t²` 加权平均更新 `x_t`，推理与验证使用 `x_t`。\n"
            "**已查明实现事故（`INCIDENT_ZERO_GRAD_BUG`）**：在 `run_batch7_gpu.py` 训练循环中写成了 "
            "`if sf is not None: set_y(ps, xs, zs)` / `elif opt is not None: opt.zero_grad(set_to_none=True)`，"
            "由于 N10 分支 `opt is None`，导致**全程每一步均漏调用梯度清零**，`p.grad` 跨所有 step 与 epoch 无限累加！"
        ),
        "added_params": "0（无新增模型参数）",
        "inference_active": "否（仅优化器）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（优化器对照 · 实现事故）",
        "source_ref": "论文方法：Schedule-Free Learning（Defazio et al., NeurIPS 2024）— **特别声明：本页数据系实现漏清梯度事故所致，绝不作为对 Schedule-Free Adam 方法本身的学术否定依据**。",
        "degradation_note": (
            "**实现事故导致崩溃**：梯度跨步无限累加致使双库 Cosine 暴跌至 `0.1638`（`-0.4770`）与 `0.1107`（`-0.4741`），"
            "RMSE 暴涨至 `0.3415` / `0.3853`，真实训练/验证曲线亦清晰呈现异常早停与发散特征。"
            "严格遵循学术诚信规范原样归档并明确标记 `INCIDENT_ZERO_GRAD_BUG`。"
        ),
        "scatter_plot": "../plots/scatter_N10.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N10.png"],
        "verdict": "INCIDENT_ZERO_GRAD_BUG（实现事故：opt=None 分支漏调 zero_grad，结果不作为方法学术否定）",
        "preproc": "Batch 7 硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组（`audit_denied_count=0`，但训练循环存在漏清梯度 bug）。",
    },
    "N11": {
        "title": "N11（StepEMA_MultiCtrl_K4）· Batch 7 硬门控初筛候选",
        "short_name": "N11_StepEMA_MultiCtrl_K4",
        "csv_name": "N11_StepEMA_MultiCtrl_K4",
        "batch_id": "Batch7_StepEMA_Plus",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 7 硬门控候选（StepEMA＋ 8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "①＋⑥ 步级 EMA ＋ 单步 K=4 独立对照细胞配对平均损失",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构（保留 LN），在 `N06 StepEMA` 基础上将每步单对照配对扩展为 K=4 重采样对照配对平均损失。",
        "mechanism": (
            "在每个 mini-batch 中对同一批扰动目标 `y`，独立重采样 `K = 4` 组同批对照细胞 `{x_ctrl^(1)..x_ctrl^(4)}` 分别前向预测，"
            "优化平均损失 `L = (1/4) Σ_{k=1}^4 ||f(x_ctrl^(k), c) - y||_2^2`，并叠加 `N06` 同款步级 EMA（`decay = min(0.995, (1+t)/(10+t))`），"
            "试图降低随机对照配对引起的梯度方差。"
        ),
        "added_params": "0（无新增模型参数；单步前向计算量增至 4×）",
        "inference_active": "否（仅训练期多对照配对与 StepEMA）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（StepEMA 扩展线对比）",
        "source_ref": "Monte Carlo 多对照配对降方差 ＋ StepEMA 的项目扩展假设。",
        "degradation_note": (
            "虽略高于 `Base_Sealed`（+0.000779 / +0.007282），但在两库均**弱于单对照 `N06`**（N06 在同 8 折为 +0.004436 / +0.026350），"
            "且两库 RMSE 均高于 Base 与 N06（`+0.000276` / `+0.001327`），多对照平均反而削弱了隐式随机正则化。"
        ),
        "scatter_plot": "../plots/scatter_N11.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N11.png"],
        "verdict": "FAIL（Batch 7 硬门控淘汰：双库均弱于 N06 且 RMSE 升高）",
        "preproc": "Batch 7 硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，同时配对 `Base_Sealed` 与 `N06`。",
    },
    "N12": {
        "title": "N12（StepEMA_InputGeneDrop）· Batch 7 硬门控初筛候选",
        "short_name": "N12_StepEMA_InputGeneDrop",
        "csv_name": "N12_StepEMA_InputGeneDrop",
        "batch_id": "Batch7_StepEMA_Plus",
        "ref_arm": "Base_Sealed",
        "category": "v12 Batch 7 硬门控候选（StepEMA＋ 8 折×3 种子）",
        "scope_type": "screening_only",
        "position": "①＋⑥ 步级 EMA ＋ 输入对照表达 15% 基因随机失活",
        "backbone_preserved": "完全保留原版 LatentAdditive 结构（保留 LN），仅在训练期对输入对照基因表达 `x` 施加 `F.dropout(x, p=0.15)` 并叠加 StepEMA。",
        "mechanism": (
            "在 `N06 StepEMA` 基础上，训练前向时对 2,000 维对照基因输入施加 `p = 0.15` 的随机基因 Dropout（`F.dropout(x, p=0.15, training=True)`），"
            "测试期关闭，试图迫使 `gene_encoder` 学习更鲁棒的共表达基态表示、减少过拟合。"
        ),
        "added_params": "0（无新增模型参数）",
        "inference_active": "否（输入 Dropout 仅训练期启用）",
        "vuln_link": "[新机制 / 漏洞一 · 扰动 LN 缩放](../diagnostics/pert-encoder-layernorm.md)（StepEMA 扩展线对比）",
        "source_ref": "去噪输入特征失活（Input Gene Dropout）＋ StepEMA 的项目正则化适配。",
        "degradation_note": (
            "在 GSE90063 上仅较 `N06` 微增 `+0.000239`（+0.004675 vs +0.004436），但在 GSE211862 上显著落后于 `N06`（+0.012747 vs +0.026350，差 `-0.0136`），"
            "且远不如同批的 `N09`（+0.016868 / +0.023174，双库 RMSE 大降），因此淘汰。"
        ),
        "scatter_plot": "../plots/scatter_N12.png",
        "curve_mode": "gate_gpu",
        "curve_plots": ["../byloss/plots/gate_N12.png"],
        "verdict": "FAIL（Batch 7 硬门控淘汰：GSE211862 显著弱于 N06，远逊于同批 N09）",
        "preproc": "Batch 7 硬门控 8 折 × 3 对齐种子 `[314, 2718, 51735]` = 每库 12 组，同时配对 `Base_Sealed` 与 `N06`。",
    },
}


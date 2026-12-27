# Track A - SoftVeto static latent anchor

<!-- [结果图](#figures) -->
[Home](../README.md#ranking) | [GSE211862 results](../gse211862.md#ranking) | [Result index](../plots/README.md) | [Sources](../sources.md) | [Metric definitions](../columns.md) | [Data and recomputation](../data/README.md) | [Figures](#figures)

> **Status.** Track A is a project-specific, inference-time module. It is not a published method with its own paper or independent publication year. The v7 project run is recorded in this repository as a controlled result. The real inspirations are the original LatentAdditive model in the **PerturBench** benchmark and the **STRING v12** protein-association resource.

## 1. Name and purpose

**Track A - SoftVeto static latent anchor** tests whether a frozen LatentAdditive checkpoint can use a biological prior to choose a latent-space anchor for a hidden single perturbation. `ExtBio` uses a static STRING v12 prior. `CtrlCoExp` is the control prior made from the visible control co-expression table. `HardPrior` always applies the candidate prior. `SoftVeto` applies a visible-condition consistency check and can reject a mismatched static prior.

The purpose is diagnostic. It asks whether an external prior can reduce hidden-target ambiguity without contaminating the hidden test answer. It does not claim to replace the LatentAdditive backbone or to provide a general published algorithm.

## 2. Verifiable sources and year

- **Backbone inspiration.** Wu et al., *PerturBench: Benchmarking Machine Learning Models for Cellular Perturbation Analysis* (NeurIPS 2025). The paper introduces the Latent Additive baseline, which encodes expression and perturbation inputs, adds their latent representations, and decodes the sum. See the [OpenReview paper](https://openreview.net/forum?id=1EJXtK3AWr) and [ML Anthology record](https://mlanthology.org/neurips/2025/wu2025neurips-perturbench/).
- **Prior source.** Szklarczyk et al., *The STRING database in 2023: protein-protein association networks and functional enrichment analyses for any sequenced genome of interest*, **Nucleic Acids Research 51(D1), 638-646 (2023)**, DOI [10.1093/nar/gkac1000](https://doi.org/10.1093/nar/gkac1000). This is the citation for STRING v12 used by the `ExtBio` prior. The [STRING reference page](https://string-db.org/cgi/access) also requests this citation.
- **Track A itself.** No independent Track A paper, DOI, or external publication year is claimed. Its implementation is a project adaptation documented by the archived method description and `data/track_a_groups.csv`.

## 3. Function

For each zero-shot hidden-target direction, the visible conditions are used to construct the normal LatentAdditive perturbation representation. A static prior supplies a candidate latent anchor for the hidden target. The SoftVeto decision is based only on visible-condition consistency. A mismatched prior is vetoed, preserving the frozen Base route for that case. `HardPrior` is the corresponding no-veto comparison. The hidden test target is never used to build the prior or to choose the gate.

## 4. Attachment to the original LatentAdditive add branch

The repository's source table and method index identify the attachment as **position 2, latent-space anchoring**, before the original position-3 latent addition. The original two encoders, elementwise latent addition, and original decoder remain the prediction path. In the notation used by this project, the unchanged backbone is `z_expr = f_expr(Ctrl)`, `z_pert = f_pert(condition)`, `z_add = z_expr + z_pert`, and `y_hat = g_dec(z_add)`. Track A acts on the perturbation-side latent anchor before `z_add`; it does not add a second decoder or fuse an external prediction.

| Component | Track A contract recorded in this repository |
|---|---|
| Inputs | Visible `Ctrl`, `B`, `C`, `AB`, `AC`, `BC`, and `ABC` conditions for the zero-shot task, plus either the static `ExtBio` STRING v12 prior or the `CtrlCoExp` control prior. |
| Insertion point | Position 2 -> 3. The prior is used to form or select a hidden-target latent anchor before the original latent vectors are added. |
| Original backbone | The two LatentAdditive encoders, latent elementwise addition, and original decoder are retained. The final prediction is produced by the original decoder. |
| Frozen/trainable parts | The clean Track A experiments reuse a frozen Base checkpoint. No Track A trainable parameter or optimizer update is reported. |
| Loss | No Track A training loss is reported because the clean experiment performs no retraining. The legacy Full432 comparison is explicitly a separate `alpha=0` forward/backward mismatch accident. |
| Gate | `HardPrior` always accepts the candidate anchor. `SoftVeto` uses a visible-condition consistency gate to veto a mismatched static prior and retain the Base route. |
| Test isolation | The prior and gate are constructed without the hidden test target. The archive contains aggregate evaluation rows, not hidden-target construction files. |

**Reproducibility boundary.** The public archive does not contain the Track A forward-pass source, the scalar interpolation coefficient, the SoftVeto threshold, or per-direction gate decisions. Therefore this page records the exact verified insertion point, inputs, frozen status, and gate role without inventing an unarchived equation or threshold. The two audit figures below make the missing loss and sample-level prediction evidence explicit.

<a id="figures"></a>

## 5. Figures

### Result figure

[Open the result PNG](../plots/method_TrackA_SoftVeto.png)

![Track A result comparison across the two main datasets](../plots/method_TrackA_SoftVeto.png)

This existing project figure shows the clean hard-prior, clean SoftVeto, and legacy accident comparisons. It is generated from the archived Track A result table and is unchanged by this documentation update.

### Training and validation loss figure

[Open the loss audit figure](../plots/track_a_training_validation_loss_audit.png)

![Track A training and validation loss audit](../plots/track_a_training_validation_loss_audit.png)

Track A has no training or validation-loss series in the archive because the clean route is a frozen-checkpoint inference experiment. The figure is an evidence-boundary audit, not a reconstructed curve.

### Prediction-vs-target scatter figure

[Open the scatter audit figure](../plots/track_a_prediction_target_scatter_audit.png)

![Track A prediction-vs-target scatter audit](../plots/track_a_prediction_target_scatter_audit.png)

`data/track_a_groups.csv` contains aggregate metrics only. It has no sample-level `y_true`/`y_pred` arrays or per-cell prediction table, so a valid scatter cannot be generated without fabricating points. The empty audit panel records that limitation.

## 6. Detailed clean-result table

Each row below is an aggregate of the linked source CSV. `n groups` is the number of direction x seed records, not a count of cells. The archived protocol has 12 directions, six seeds (`42`, `314`, `2718`, `37769`, `44345`, `51735`), and 72 paired records per dataset and method. The source table has no cell-count field.

### GSE90063

Source for every row: [`data/track_a_groups.csv`](../data/track_a_groups.csv). Baseline is `Base:clean_latent_anchor` from the same dataset and rows.

| Dataset | Fold/seed coverage | Method | n groups | Cosine logFC | Delta Cos vs Base | MMD PCA | RMSE | same_r | win public mean |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| GSE90063 | 12 folds x 6 seeds | Base | 72 | 0.713499 | 0.000000 | 5.754621 | 0.098212 | -0.005253 | 9/72 |
| GSE90063 | 12 folds x 6 seeds | Clean-HardPrior-ExtBio | 72 | 0.728108 | +0.014609 | 5.705197 | 0.094441 | -0.000907 | 19/72 |
| GSE90063 | 12 folds x 6 seeds | Clean-SoftVeto-ExtBio | 72 | 0.718164 | +0.004665 | 5.741207 | 0.097059 | -0.005937 | 9/72 |
| GSE90063 | 12 folds x 6 seeds | Clean-SoftVeto-ExtBio+MeanCorr | 72 | 0.718164 | +0.004665 | 0.396119 | 0.097059 | -0.005937 | 9/72 |
| GSE90063 | 12 folds x 6 seeds | Clean-SoftVeto-CtrlCoExp | 72 | 0.716234 | +0.002735 | 5.746500 | 0.097533 | -0.005345 | 9/72 |

### GSE211862

Source for every row: [`data/track_a_groups.csv`](../data/track_a_groups.csv). Baseline is `Base:clean_latent_anchor` from the same dataset and rows.

| Dataset | Fold/seed coverage | Method | n groups | Cosine logFC | Delta Cos vs Base | MMD PCA | RMSE | same_r | win public mean |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| GSE211862 | 12 folds x 6 seeds | Base | 72 | 0.668908 | 0.000000 | 6.560399 | 0.113509 | 0.880386 | 72/72 |
| GSE211862 | 12 folds x 6 seeds | Clean-HardPrior-ExtBio | 72 | 0.602474 | -0.066434 | 7.391993 | 0.168532 | 0.807815 | 72/72 |
| GSE211862 | 12 folds x 6 seeds | Clean-SoftVeto-ExtBio | 72 | 0.666249 | -0.002658 | 6.610131 | 0.116810 | 0.877784 | 72/72 |
| GSE211862 | 12 folds x 6 seeds | Clean-SoftVeto-ExtBio+MeanCorr | 72 | 0.666291 | -0.002616 | 0.542885 | 0.116810 | 0.877784 | 72/72 |
| GSE211862 | 12 folds x 6 seeds | Clean-SoftVeto-CtrlCoExp | 72 | 0.668908 | 0.000000 | 6.560399 | 0.113509 | 0.880386 | 72/72 |

**Correction.** The `Clean-HardPrior-ExtBio` GSE211862 Cosine value is **0.602474**. The minus sign belongs only to its Delta Cos vs Base (`-0.066434`).

### Legacy accident comparison

Legacy rows are retained as a separate engineering accident comparison. They use the `legacy_Full432_alpha0_training_mismatch` suffix in the same [`track_a_groups.csv`](../data/track_a_groups.csv) and are not evidence for the clean module.

| Dataset | Method | n groups | Cosine logFC | Delta Cos vs legacy Base | RMSE | same_r | win public mean |
|---|---|---:|---:|---:|---:|---:|---:|
| GSE90063 | Legacy-HardPrior-ExtBio | 72 | 0.705526 | -0.007973 | 0.098365 | -0.017025 | 51/72 |
| GSE90063 | Legacy-SoftVeto-ExtBio | 72 | 0.706012 | -0.007487 | 0.098255 | -0.016758 | 60/72 |
| GSE90063 | Legacy-SoftVeto-CtrlCoExp | 72 | 0.697568 | -0.015931 | 0.100262 | 0.001976 | 58/72 |
| GSE211862 | Legacy-HardPrior-ExtBio | 72 | 0.519019 | -0.149888 | 0.210011 | 0.637798 | 27/72 |
| GSE211862 | Legacy-SoftVeto-ExtBio | 72 | 0.495116 | -0.173792 | 0.216852 | 0.601711 | 23/72 |
| GSE211862 | Legacy-SoftVeto-CtrlCoExp | 72 | 0.599785 | -0.069122 | 0.161867 | 0.804471 | 25/72 |

## 7. Interpretation and evidence limits

- The static hard prior improves GSE90063 Cosine by `+0.014609` but degrades GSE211862 by `-0.066434`.
- SoftVeto limits the GSE211862 damage to about `-0.002658` while retaining a smaller GSE90063 gain of `+0.004665`.
- The clean results support a gate-and-fallback engineering diagnosis. They do not establish a cross-dataset universal prior, a biological causal mechanism, or a published new method.
- Aggregate scores cannot establish training convergence, loss stability, or sample-level calibration. Those records are absent from the archive and are shown as missing evidence above.

[Home](../README.md#ranking) | [Result index](../plots/README.md) | [Sources](../sources.md) | [Data dictionary](../data/README.md)

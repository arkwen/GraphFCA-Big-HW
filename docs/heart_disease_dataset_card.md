# Dataset card: UCI Heart Disease — Cleveland subset

## 1. Intended use

The dataset is used as a small, public research benchmark for developing and comparing:
- classical machine-learning classifiers;
- a cosine-similarity GraphSAGE baseline;
- a concept-lattice graph branch;
- the combined CLSAGE-style architecture.

It is not intended for clinical use, patient triage, medical advice or real-world diagnosis.

## 2. Provenance and scope

The UCI Heart Disease collection contains records from four institutions. The processed Cleveland subset is the established subset used in much of the historical machine-learning literature.

- UCI dataset ID: 45
- Cleveland observations: 303
- Predictors: 13
- Target: `num`
- Original target values: 0–4
- Missing values: yes

UCI describes `num = 0` as no presence of heart disease and values 1–4 as presence of heart disease. The traditional benchmark therefore uses the binary mapping `num == 0` versus `num > 0`.

Original creators: Andras Janosi, William Steinbrunn, Matthias Pfisterer and Robert Detrano.

Primary source: https://archive.ics.uci.edu/dataset/45/heart+disease  
Dataset DOI: https://doi.org/10.24432/C52P4X

## 3. Target distribution

| Original `num` | Meaning | Count |
|---:|---|---:|
| 0 | No disease | 164 |
| 1 | Disease present, level 1 | 55 |
| 2 | Disease present, level 2 | 36 |
| 3 | Disease present, level 3 | 35 |
| 4 | Disease present, level 4 | 13 |
| | **Total** | **303** |

Primary binary task:

| Binary target | Mapping | Count |
|---|---|---:|
| 0 | `num == 0` | 164 |
| 1 | `num > 0` | 139 |

The five-level target is retained in the raw dataset and EDA. Its smallest class contains only 13 observations, so the binary task is the primary modelling task. Any five-class experiment must be explicitly labelled exploratory and evaluated carefully.

## 4. Predictors and semantic types

| Feature | Description | Proposed modelling type |
|---|---|---|
| `age` | Age in years | Numeric |
| `sex` | Biological sex code (0/1 in this file) | Binary categorical |
| `cp` | Chest-pain type (1–4) | Nominal categorical |
| `trestbps` | Resting blood pressure (mm Hg) | Numeric |
| `chol` | Serum cholesterol (mg/dl) | Numeric |
| `fbs` | Fasting blood sugar > 120 mg/dl | Binary categorical |
| `restecg` | Resting ECG result (0–2) | Categorical |
| `thalach` | Maximum heart rate achieved | Numeric |
| `exang` | Exercise-induced angina (0/1) | Binary categorical |
| `oldpeak` | ST depression induced by exercise relative to rest | Numeric |
| `slope` | Slope of peak exercise ST segment (1–3) | Ordinal categorical |
| `ca` | Number of major vessels coloured by fluoroscopy (0–3) | Discrete count / ordinal |
| `thal` | Thallium test result (coded categories) | Nominal categorical |

### Missingness

In the processed Cleveland file:
- `ca`: 4 missing values;
- `thal`: 2 missing values;
- all other predictors and the target: no missing values;
- total: 6 missing predictor values.

The notebook verifies these counts from the fetched data rather than assuming them.

## 5. Risks and limitations

1. **Small sample.** With 303 observations, model variance can be high. A large neural architecture may overfit.
2. **Historical cohort.** The dataset dates from the late 1980s and should not be treated as representative of modern clinical populations.
3. **Target construction.** The binary target is derived from the original five-level `num` field. Preserve the original field and document this mapping.
4. **Potential diagnostic proximity.** `ca` and `thal` are based on additional diagnostic testing and may carry information closely related to the target. Their availability may not match an early-screening scenario. Include an ablation that excludes them.
5. **Missing data.** Missing values must be imputed within each training fold. Do not impute the full dataset before cross-validation.
6. **Demographic variable.** `sex` is a demographic attribute. Report its use transparently and discuss possible bias and subgroup performance if sample sizes allow.
7. **No clinical claims.** Predictive performance on this benchmark is not evidence of clinical validity or utility.

## 6. Proposed experimental protocol

- Primary target: binary `num > 0`.
- Evaluation: stratified cross-validation; use identical folds for every model.
- Reproducibility: fixed split seeds and repeated model seeds.
- Metrics: F1, balanced accuracy, ROC-AUC, PR-AUC, sensitivity and specificity. Report confusion matrices.
- Baselines: logistic regression, kNN, SVM, decision tree, random forest and a gradient-boosting model.
- Graph baselines: GraphSAGE on a cosine-similarity graph; concept branch alone; CLSAGE fusion.
- Leakage prevention: fit preprocessing, binning, concept selection and graph construction on each training fold only.
- Sensitivity analysis: `k`, concept selection strategy, number of retained concepts and concept-graph edge-density threshold `β`.
- Ablation: with and without `ca` and `thal`; compare binarization schemes.

## 7. Binarization candidates for FCA

Do not finalize thresholds before EDA. Candidate approaches:

- Nominal categorical features: one-hot attributes with explicit, documented category labels.
- Binary features: use interpretable yes/no attributes; decide consistently whether to encode one state or both complementary states.
- Numeric features: compare quantile binning learned on the training fold with domain-motivated thresholds where defensible.
- Ordinal features (`slope`, and potentially `ca`): compare one-hot categories with cumulative threshold attributes.

All generated attribute names should be human-readable, e.g. `age__q1`, `cp__asymptomatic`, `thal__reversible_defect`.

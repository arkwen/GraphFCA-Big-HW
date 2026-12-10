# Dataset card: Heart Disease (Cleveland)

## Purpose

This dataset is used to compare classical classifiers, GraphSAGE and the CLSAGE-style architecture. The goal is to study how a concept lattice can add structured, interpretable information to a graph model.

The experiments are for coursework and research practice. They are not intended for clinical use or medical decision-making.

## Source

The project uses the 303-record Cleveland subset provided by the [UCI Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease).

- UCI dataset ID: 45
- Records: 303
- Predictors: 13
- Target column: `num`
- Original target values: 0, 1, 2, 3 and 4
- Missing values: yes

The UCI documentation defines `num = 0` as absence of heart disease and values 1 to 4 as presence of heart disease. This project uses that mapping for the primary binary task.

Original contributors: Andras Janosi, William Steinbrunn, Matthias Pfisterer and Robert Detrano.

Dataset DOI: [10.24432/C52P4X](https://doi.org/10.24432/C52P4X)

## Target

| Original `num` | Meaning in this project | Count |
|---:|---|---:|
| 0 | No disease | 164 |
| 1 | Disease present | 55 |
| 2 | Disease present | 36 |
| 3 | Disease present | 35 |
| 4 | Disease present | 13 |
| | **Total** | **303** |

The primary target is defined as:

```python
heart_disease = (num > 0).astype(int)
```

This gives 164 records in class 0 and 139 records in class 1. The original target is kept in the data for EDA. Five-class modelling may be considered later, but class 4 has only 13 records.

## Features

| Feature | Description | Type for preprocessing |
|---|---|---|
| `age` | Age in years | Numeric |
| `sex` | Sex code: 0 female, 1 male | Binary categorical |
| `cp` | Chest pain type: 1 typical angina, 2 atypical angina, 3 non-anginal pain, 4 asymptomatic | Nominal categorical |
| `trestbps` | Resting blood pressure, mm Hg | Numeric |
| `chol` | Serum cholesterol, mg/dl | Numeric |
| `fbs` | Fasting blood sugar above 120 mg/dl | Binary categorical |
| `restecg` | Resting ECG result, categories 0 to 2 | Nominal categorical |
| `thalach` | Maximum heart rate achieved | Numeric |
| `exang` | Exercise-induced angina | Binary categorical |
| `oldpeak` | ST depression induced by exercise relative to rest | Numeric |
| `slope` | Slope of the peak exercise ST segment, categories 1 to 3 | Ordinal categorical |
| `ca` | Number of major vessels visualized by fluoroscopy, 0 to 3 | Discrete ordinal |
| `thal` | Thallium test result: 3 normal, 6 fixed defect, 7 reversible defect | Nominal categorical |

## Missing values

The processed Cleveland data has six missing predictor values:

| Feature | Missing values | Share of records |
|---|---:|---:|
| `ca` | 4 | 1.32% |
| `thal` | 2 | 0.66% |

There are no missing target values. Imputation must be fitted within each training fold. Do not impute the full dataset before cross-validation.

## Notes from EDA

The original target is moderately imbalanced: 164 records have `num = 0` and 139 have `num > 0`.

The fields `ca` and `thal` describe results from additional diagnostic procedures. In this sample, both are strongly associated with the target:

- The share of positive records increases from 26.1% for `ca = 0` to 85.0% for `ca = 3`.
- The share is 22.3% for `thal = 3`, 66.7% for `thal = 6` and 76.1% for `thal = 7`.

These associations do not by themselves prove data leakage. However, the two fields may not be available in every screening setting. Model evaluation should therefore include both the full 13-feature set and an 11-feature variant without `ca` and `thal`. The second experiment is a feature-availability comparison, not a clinical estimate of screening performance.

## Binarization experiment

The current preprocessing experiment is implemented in `notebooks/02_binarization.ipynb`.

- Numeric features: compare 3 and 4 quantile bins. Boundaries are fitted on training records only, and duplicate quantiles are removed.
- Nominal features: one-hot attributes with fixed category definitions.
- Binary features: one positive-state attribute for each field.
- Ordinal features: compare one-hot categories with cumulative thresholds.
- Missing values in `ca` and `thal`: explicit missing-value attributes.

The clinical-reference context uses two fixed boundary sets:

- `trestbps`: 120, 130 and 140 mm Hg, interpreted as systolic reference bands. The UCI data dictionary describes this only as resting blood pressure on admission and does not specify systolic or diastolic pressure. This interpretation is therefore an explicit assumption. The AHA/ACC guideline uses both systolic and diastolic values and repeated measurements, so these attributes are not full blood-pressure categories.
- `chol`: 200 and 240 mg/dL for total cholesterol, following the historical NCEP ATP III categories. These are reference labels only. The 2026 AHA/ACC dyslipidemia guideline relies on a wider lipid profile and risk assessment, so these cutpoints must not be read as current treatment recommendations.

Age, maximum heart rate and `oldpeak` keep three-bin training-fold quantiles in this hybrid context. No clinical threshold is assigned to `fbs`, because the dataset stores it only as an indicator for fasting glucose above 120 mg/dL. The recorded `oldpeak` value also lacks enough ECG detail to apply a full exercise-test criterion.

The reusable implementation is in `src/graphfca/data/binarization.py`. The notebook compares four quantile-based contexts and one clinical-reference context using one stratified split and checks that the train and test matrices have the same attribute schema. For the final model evaluation, the same fitting procedure must be repeated inside every cross-validation fold.

The number of unique object profiles is reported as a basic context statistic. It is not the number of formal concepts in the lattice. The executed quantile experiment produced 238 to 240 unique profiles among 242 training objects, which suggests that the exact lattice may be large. This will be measured directly in the next stage.

The EDA notebook also records the main distribution patterns and explains why the strong associations of `ca` and `thal` need a separate feature-availability comparison.

## Limitations

1. The sample is small, so model estimates may have high variance.
2. The data was collected decades ago and may not represent current patient populations.
3. The original target has five values, but the main task combines values 1 to 4 into one positive class.
4. The availability and timing of `ca` and `thal` may differ across intended use cases.
5. The `sex` field is a demographic variable. Its use should be reported, and subgroup results should be treated cautiously because the sample is small.
6. Performance on this benchmark does not establish clinical validity or utility.

## Evaluation plan

- Use stratified cross-validation with identical folds for all models.
- Fit preprocessing separately within each training fold.
- Report F1, balanced accuracy, ROC-AUC, PR-AUC, sensitivity, specificity and confusion matrices.
- Compare Logistic Regression, kNN, SVM, Decision Tree, Random Forest and gradient boosting.
- Compare GraphSAGE on a cosine-similarity graph, the concept branch and CLSAGE.
- Study the effect of the number of neighbours, concept selection strategy, number of retained concepts and edge-density threshold `beta`.
- Compare the full feature set with the variant without `ca` and `thal`.


## References for clinical-reference thresholds

1. Jones et al. (2025), [2025 AHA/ACC Guideline for the Prevention, Detection, Evaluation, and Management of High Blood Pressure in Adults](https://doi.org/10.1161/CIR.0000000000001356).
2. National Heart, Lung, and Blood Institute, [NCEP ATP III Guidelines At-A-Glance](https://www.nhlbi.nih.gov/files/docs/guidelines/atglance.pdf). The total-cholesterol categories are retained as a historical reference classification.
3. Blumenthal et al. (2026), [2026 AHA/ACC Guideline on the Management of Dyslipidemia](https://professional.heart.org/en/science-news/2026-guideline-on-the-management-of-dyslipidemia).

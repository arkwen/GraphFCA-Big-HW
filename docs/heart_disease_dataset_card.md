# Dataset card: Heart Disease (Cleveland)

## Purpose

The Cleveland dataset is used to compare classical classifiers, GraphSAGE and a CLSAGE-style model with a formal-concept branch. The experiments are for coursework and research practice. They are not intended for clinical use.

## Source

The project uses the 303-record Cleveland subset from the [UCI Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease).

- UCI dataset ID: 45
- Records: 303
- Predictors: 13
- Target column: num
- Original target values: 0, 1, 2, 3 and 4
- Missing predictor values: 6

Original contributors: Andras Janosi, William Steinbrunn, Matthias Pfisterer and Robert Detrano.

Dataset DOI: [10.24432/C52P4X](https://doi.org/10.24432/C52P4X)

## Target

| Original num | Meaning in this project | Count |
|---:|---|---:|
| 0 | No disease | 164 |
| 1 | Disease present | 55 |
| 2 | Disease present | 36 |
| 3 | Disease present | 35 |
| 4 | Disease present | 13 |
| | **Total** | **303** |

The binary target is:

    heart_disease = (num > 0).astype(int)

Class 0 contains 164 records and class 1 contains 139. The original target is retained for EDA. Five-class modelling is not part of the main experiments; class 4 has only 13 records.

## Features

| Feature | Description | Type for preprocessing |
|---|---|---|
| age | Age in years | Numeric |
| sex | Sex code: 0 female, 1 male | Binary categorical |
| cp | Chest pain type: 1 typical angina, 2 atypical angina, 3 non-anginal pain, 4 asymptomatic | Nominal categorical |
| trestbps | Resting blood pressure, mm Hg | Numeric |
| chol | Serum cholesterol, mg/dl | Numeric |
| fbs | Fasting blood sugar above 120 mg/dl | Binary categorical |
| restecg | Resting ECG result, categories 0 to 2 | Nominal categorical |
| thalach | Maximum heart rate achieved | Numeric |
| exang | Exercise-induced angina | Binary categorical |
| oldpeak | ST depression induced by exercise relative to rest | Numeric |
| slope | Slope of the peak exercise ST segment, categories 1 to 3 | Ordinal categorical |
| ca | Number of major vessels visualized by fluoroscopy, 0 to 3 | Discrete ordinal |
| thal | Thallium test result: 3 normal, 6 fixed defect, 7 reversible defect | Nominal categorical |

## Missing values

There are six missing predictor values:

| Feature | Missing values | Share of records |
|---|---:|---:|
| ca | 4 | 1.32% |
| thal | 2 | 0.66% |

There are no missing target values. Missing values in ca and thal are represented by explicit attributes in the formal context. Any imputation used for a conventional tabular baseline must be fitted on training data only.

## Notes from EDA

The target contains 164 records with num = 0 and 139 with num > 0.

The fields ca and thal describe additional diagnostic procedures. In this sample, both are strongly associated with the target:

- The share of positive records increases from 26.1% for ca = 0 to 85.0% for ca = 3.
- The share is 22.3% for thal = 3, 66.7% for thal = 6 and 76.1% for thal = 7.

These associations do not prove data leakage. However, ca and thal may not be available in every screening setting. Notebook 08 compares the full feature set with a version that excludes these two fields. This is a feature-availability analysis, not an estimate of screening performance.

## Binarization

The reusable implementation is in src/graphfca/data/binarization.py. The experiments are in Notebook 02.

- Numeric features: 3 or 4 quantile bins. Boundaries are fitted on training records only. Duplicate quantiles are removed.
- Nominal features: one-hot attributes with fixed category definitions.
- Binary features: one attribute for the positive state.
- Ordinal features: one-hot categories or cumulative thresholds.
- Missing values in ca and thal: explicit missing-value attributes.

The clinical-reference context uses fixed cutpoints for two variables:

- trestbps: 120, 130 and 140 mm Hg, treated as systolic reference bands. The UCI data dictionary describes this field as resting blood pressure on admission and does not specify systolic or diastolic pressure. The systolic interpretation is therefore an assumption. These attributes do not classify a patient as normotensive or hypertensive. The AHA/ACC guideline also uses repeated measurements, which are not available here.
- chol: 200 and 240 mg/dL for total cholesterol, following the historical NCEP ATP III categories. These are reference labels, not current treatment rules. The 2026 AHA/ACC dyslipidemia guideline uses a wider lipid profile and risk assessment.

Age, maximum heart rate and oldpeak use three-bin quantiles in this context. No additional clinical threshold is assigned to fbs because the dataset stores it only as an indicator for glucose above 120 mg/dL. The stored oldpeak value is not sufficient to apply a complete exercise-test criterion.

The notebook compares four quantile-based contexts and one clinical-reference context. Data-derived cutpoints are fitted on training records and reused for held-out records. Context and lattice sizes can differ between the outer and inner training partitions.

The number of unique object profiles is reported separately from the number of formal concepts.

## Experiment protocol

The notebooks use a fixed stratified split: 242 records for development and 61 for the outer holdout. Within the development partition, 193 records are used for model training and 49 for validation. Neural models are run with five random seeds.

The 49-record validation set is used both for early stopping and for reporting validation metrics in Notebooks 07, 08 and 10. These scores are exploratory. The 61-record outer holdout has been evaluated in Notebook 09 and must not be used for further model selection.

The project reports balanced accuracy, F1, precision, recall, ROC-AUC, average precision and confusion matrices. The main comparison includes Logistic Regression, RBF SVM, kNN, Random Forest, MLP, GraphSAGE, concept-only, CLSAGE-add and CLSAGE-concat.

## Limitations

1. The dataset is small and was collected decades ago.
2. The main task combines original target values 1 to 4 into one positive class.
3. The availability and timing of ca and thal depend on the intended use.
4. The sex field is a demographic variable. Subgroup results would be uncertain because the sample is small.
5. The four classical baselines use q3 one-hot attributes. A conventional baseline on the original mixed-type table is not included.
6. Validation is used for both early stopping and metric reporting. The outer holdout is one small split.
7. Performance on this dataset does not establish clinical validity or utility.

## Further work

- Add a baseline on the original 13-column mixed-type table, with preprocessing fitted inside each training fold.
- Use a resampling protocol that separates early stopping from evaluation.
- Repeat all four classical baselines across all five formal contexts.
- Add calibration analysis, uncertainty estimates across data splits and threshold-specific clinical utility analysis.
- Compare binary and weighted concept adjacency in a controlled ablation.
- Evaluate on an independent cohort.
- Define the prediction time point and exclude variables that would not be available then.

## References for clinical-reference thresholds

1. Jones et al. (2025), [2025 AHA/ACC Guideline for the Prevention, Detection, Evaluation, and Management of High Blood Pressure in Adults](https://doi.org/10.1161/CIR.0000000000001356).
2. National Heart, Lung, and Blood Institute, [NCEP ATP III Guidelines At-A-Glance](https://www.nhlbi.nih.gov/files/docs/guidelines/atglance.pdf). The total-cholesterol categories are retained as a historical reference classification.
3. Blumenthal et al. (2026), [2026 AHA/ACC Guideline on the Management of Dyslipidemia](https://professional.heart.org/en/science-news/2026-guideline-on-the-management-of-dyslipidemia).

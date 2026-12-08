# GraphFCA — Heart Disease dataset setup

This starter pack begins the GraphFCA implementation with the **Cleveland subset** of the UCI Heart Disease dataset.

## Dataset decision

- Source: UCI Machine Learning Repository, dataset 45 — Heart Disease.
- Subset: processed Cleveland data.
- Observations: 303.
- Predictors: 13.
- Original target: `num`, with values 0, 1, 2, 3, 4.
- Primary task: binary classification, `heart_disease = 1` when `num > 0`, otherwise `0`.
- Original target distribution: 0: 164, 1: 55, 2: 36, 3: 35, 4: 13.
- Binary target distribution: no disease: 164, disease present: 139.
- Missing values in the processed Cleveland file: `ca`: 4, `thal`: 2; 6 missing predictor values in total.

The binary formulation follows the historical UCI description: distinguish target value 0 from values 1–4. The original five-level target is retained for exploratory analysis and is not discarded.

## Start here

1. Install dependencies: `pip install -r requirements.txt`
2. Open `notebooks/01_heart_disease_eda.ipynb`.
3. Run all cells. The notebook downloads the dataset through `ucimlrepo`.
4. Review `docs/heart_disease_dataset_card.md` before implementing preprocessing.

## Important experimental rules

- Never use `num` or the derived binary target as a predictor.
- Learn imputers, scalers, binning thresholds and feature selection inside each training fold only.
- Build the FCA context and concept graph from training observations only.
- Test observations must be attached to the already-built training graph at inference time; they must not participate in lattice construction or concept selection.
- Report binary classification as the primary task. The five-level target is strongly imbalanced, especially class 4 (13 observations), so five-class results should be exploratory unless a suitable evaluation protocol is justified.
- Treat the dataset as a historical research benchmark, not as a clinically validated diagnostic model.

## Source and attribution

UCI Machine Learning Repository, Heart Disease dataset (ID 45), originally donated in 1988. Original contributors: Andras Janosi, William Steinbrunn, Matthias Pfisterer and Robert Detrano.

Dataset DOI: https://doi.org/10.24432/C52P4X  
Official page: https://archive.ics.uci.edu/dataset/45/heart+disease

The repository's current UCI record should be checked for licensing and citation details before redistributing the raw data. This starter pack does not redistribute the dataset; it downloads it from UCI at runtime.

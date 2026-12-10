# GraphFCA

Course project on combining GraphSAGE with Formal Concept Analysis (FCA).

The project follows the CLSAGE idea from Shao et al. (2023), using a classical concept lattice mined from binary attributes. Concept selection and the final concept graph are implemented as separate stages.

The assignment is available in [HW README](HW%20README.md).

## Dataset

The experiments use the Cleveland subset of the UCI Heart Disease dataset.

- 303 patient records
- 13 input features
- Original target: `num`, with values from 0 to 4
- Main task: binary classification, where `num = 0` means no disease and `num > 0` means disease is present
- Target distribution: 164 records without disease and 139 with disease
- Missing values: 4 in `ca` and 2 in `thal`

The original five-level target is kept for analysis. The binary target is used for the main classification experiments.

Dataset source: [UCI Heart Disease](https://archive.ics.uci.edu/dataset/45/heart+disease)  
DOI: [10.24432/C52P4X](https://doi.org/10.24432/C52P4X)

## Current state

### Completed

- Cleveland subset loaded and inspected, with the binary target defined as `num > 0`.
- Five binary formal-context configurations implemented: `q3_onehot`, `q3_cumulative`, `q4_onehot`, `q4_cumulative`, and `clinical_reference`.
- Full classical concept lattices mined with Caspailleur. Direct Hasse cover relations are retained for concept-graph construction.
- FCApy and NetworkX used for lattice and graph visualisation.
- Concept support, intent size, delta-stability, separation, log-lift and training-set class composition inspected.
- Five concept-selection criteria compared in Notebook 05: support, delta-stability, separation, log-lift and purity.
- Weighted concept adjacency, beta-based density pruning and shared GraphSAGE encoder implemented.
- Sample-level GraphSAGE, concept-only, CLSAGE-add and CLSAGE-concat models implemented.
- Sensitivity to `k` and `beta` evaluated in Notebook 08.
- Feature ablation without `ca` and `thal` evaluated in Notebook 08.
- Four classical ML baselines implemented on the `q3_onehot` formal context and evaluated in Notebooks 07 and 09: Logistic Regression, RBF SVM, kNN and Random Forest. Raw-table baselines remain to be added.
- Final comparison on the fixed 61-record outer test partition completed in Notebook 09.
- Concept catalogue, individual prediction decomposition and a prediction-linked Hasse subgraph added in Notebook 09.
- Five-context validation experiment and domain-readable concept explanations added in Notebook 10.
- Final written report and 12-slide presentation prepared from the compiled notebook results. Both state the validation and external-validity limitations explicitly.

### Baseline audit

The homework asks for at least four standard ML methods. The current project meets that requirement.

| Baseline | Current implementation | Assessment |
|---|---|---|
| Logistic Regression | StandardScaler, L2 regularisation (scikit-learn default), balanced class weights | Appropriate linear reference |
| RBF SVM | StandardScaler, RBF kernel, `C=1`, balanced class weights, probability estimates enabled | Appropriate nonlinear reference |
| kNN | StandardScaler, `k=7`, distance weighting | Appropriate instance-based reference, but scaling of rare binary attributes should be tested |
| Random Forest | 400 trees, square-root feature sampling, minimum leaf size 2, balanced class weights | Appropriate nonlinear tree-ensemble reference |

In Notebooks 07 and 09, these four methods receive the same `q3_onehot` binary attributes as the neural models. This is a useful controlled comparison: it tests whether the graph and concept architecture adds value beyond standard learners using the same representation.

There are two important qualifications:

- Notebook 10 compares all five contexts using only Logistic Regression and Random Forest as classical baselines. RBF SVM and kNN are not yet repeated across all five contexts.
- The classical hyperparameters are fixed rather than systematically tuned using the same cross-validation budget as the neural models. The current comparison is a reasonable baseline suite, but not an exhaustive or fully optimised benchmark.

The four algorithms are a valid first baseline suite, but the current comparison is representation-matched rather than a full comparison against conventional tabular ML: all four receive the same discretised `q3_onehot` matrix as the neural models.

The current report presents the implemented representation-matched track on `q3_onehot`. The original mixed-type table baseline remains an important missing experiment. A complete future comparison should keep two tracks separate:

1. **Main tabular baselines:** train standard ML models on the original 13-column mixed-type patient table. Use numeric imputation and scaling for Logistic Regression, RBF SVM and kNN; explicit categorical imputation and one-hot encoding for nominal variables; and a documented treatment of ordinal variables such as `slope` and `ca`. Fit every preprocessing step inside a scikit-learn Pipeline/ColumnTransformer using only the training partition. Random Forest should use the same leakage-safe feature preparation, without requiring numeric scaling.
2. **Representation-matched baselines:** retain the existing Logistic Regression, RBF SVM, kNN and Random Forest results on `q3_onehot`. Add Bernoulli Naive Bayes and, ideally, a DummyClassifier as simple controls. These models help isolate the value of the graph/concept architecture from the choice of input representation.

Do not treat the integer codes of nominal variables such as `cp`, `restecg` or `thal` as continuous measurements. The original-table preprocessing must preserve their categorical meaning. The two tracks answer different questions and should not be collapsed into a single leaderboard.

### What the current results support

Notebook 09 evaluates the `q3_onehot` setup on the 61-record outer test partition:

- kNN has the highest single-model balanced accuracy (0.886) and F1 (0.877) among the reported models.
- The five-seed MLP ensemble has the highest ROC-AUC (0.949) and average precision (0.945). Across individual seeds, MLP averages ROC-AUC 0.947 and average precision 0.943.
- Across five neural seeds, CLSAGE-concat averages ROC-AUC 0.943 and average precision 0.933, compared with 0.937 and 0.925 for sample-only GraphSAGE. Its balanced accuracy and F1 (0.861 and 0.852) are almost unchanged relative to GraphSAGE (0.863 and 0.853).
- CLSAGE-add averages ROC-AUC 0.938 and average precision 0.925, close to GraphSAGE at 0.937 and 0.925. Its thresholded metrics are also similar.
- The five-seed CLSAGE-add ensemble reaches balanced accuracy 0.871, F1 0.862, ROC-AUC 0.942 and average precision 0.929. The GraphSAGE ensemble has the same balanced accuracy and F1, with ROC-AUC 0.938 and average precision 0.927.

The CLSAGE-concat results show a small improvement in ranking metrics over GraphSAGE on this holdout, but not in balanced accuracy or F1. MLP remains stronger on ROC-AUC and average precision, while kNN remains stronger on balanced accuracy and F1. Given the 61-record test set, these differences should be treated as preliminary rather than statistically established. The clearest contribution demonstrated so far is the additional concept-based representation and the ability to inspect concept-level contributions, not a consistent overall improvement in classification quality.

Notebook 10 reports an exploratory comparison of five contexts on a 49-record validation partition. It uses five random seeds for neural models, but the same partition is used for early stopping and metric reporting. The resulting scores are useful for comparing configurations during development; they should not be presented as an unbiased final estimate of generalisation.

### Not completed / remaining limitations

- Add the main classical ML comparison on the original mixed-type patient table, with leakage-safe imputation, categorical encoding and scaling fitted inside each training fold.
- Keep a separate representation-matched comparison on formal-context attributes. Repeat all four existing classical models across the five contexts if the comparison of binarisations is intended to include traditional ML as well as neural models.
- Add a majority-class `DummyClassifier` and Bernoulli Naive Bayes as controls for the binary formal contexts.
- Tune classical hyperparameters using the same development data budget and split protocol as the neural models; do not tune against the already inspected outer test set.
- Compare alternative kNN distance/scaling choices. Standardising binary columns can give rare attributes disproportionate influence on Euclidean distance.
- Use a more rigorous common model-selection protocol. In particular, separate early stopping from evaluation in Notebook 10, or use nested/repeated stratified cross-validation with the full binarisation, lattice mining and concept selection rebuilt inside every training fold.
- Add uncertainty estimates over data splits or bootstrap samples. The reported neural seed standard deviations measure variation across initialisations on the same records; they are not confidence intervals for population performance.
- Add probability calibration analysis (for example, Brier score and calibration curves) and, before any decision-support claim, threshold-specific clinical utility analysis.
- Add a controlled binary-versus-weighted concept-adjacency ablation to isolate the effect of multi-valued edge weights.
- Evaluate on an independent external cohort and, eventually, prospectively in the intended workflow. The 303-record Cleveland subset and its 61-record holdout do not constitute clinical validation.
- Define the intended prediction time point and exclude predictors that would not be available then. In particular, `ca` and `thal` are additional diagnostic-test variables and can create information-timing concerns.

The final report and 12-slide presentation summarise the current compiled experiments. The outer test results in Notebook 09 have already been inspected and reported. Do not use that same test partition to select new contexts, hyperparameters, thresholds or architectures. Further model development should use resampling within the development data; a genuinely confirmatory result requires new independent evaluation data.

## Project structure

```text
.
├── docs/
│   ├── fca_libraries.md
│   └── heart_disease_dataset_card.md
├── notebooks/
│   ├── 01_heart_disease_eda.ipynb
│   ├── 02_binarization.ipynb
│   ├── 03_formal_concepts.ipynb
│   ├── 04_hasse_diagram.ipynb
│   ├── 05_concept_selection.ipynb
│   ├── 06_concept_graph.ipynb
│   ├── 07_graphsage_model.ipynb
│   ├── 08_sensitivity_ablation.ipynb
│   ├── 09_final_evaluation.ipynb
│   └── 10_context_comparison_interpretability.ipynb
├── src/
│   └── graphfca/
│       └── data/
│           ├── binarization.py
│           └── schema.py
├── tests/
│   ├── conftest.py
│   ├── test_binarization.py
│   └── test_caspailleur.py
├── HW README.md
└── requirements.txt
```

## Setup

Use Python 3.10 or newer.

```bash
pip install -r requirements.txt
jupyter lab
```

Run the notebooks from the repository root. Caspailleur performs the concept mining, while FCApy and NetworkX are used for visualisation.

Run the test suite with:

```bash
pytest
```

## Experiment rules

- Do not use `num` or the derived binary target as an input feature.
- Fit binning thresholds, imputation, scaling and encoding on the training partition only.
- Build the formal context, concept lattice and concept graph from training records only.
- Keep validation and test labels out of concept mining and structural concept selection.
- Use identical data splits when comparing models and representations.
- Report results as benchmark experiments. This dataset is not a clinical validation set.
- Interpret concept-level label proportions as descriptive associations, not clinical rules or individual risks.
- Restrict predictors to information available at the intended decision point; treat post-diagnostic variables with explicit caution.
- Do not use the inspected outer test partition to choose further settings. New confirmatory claims require independent evaluation data.

## References

1. Shao et al. (2023), [Graph neural networks induced by concept lattices for classification](https://doi.org/10.1016/j.ijar.2023.01.001).
2. Hamilton et al. (2017), [Inductive Representation Learning on Large Graphs](https://proceedings.neurips.cc/paper/2017/file/5dd9db5e033da9c6fb5ba83c7a7ebea9-Paper.pdf).
3. Kuznetsov and Makhalova (2018), [On interestingness measures of formal concepts](https://doi.org/10.1016/j.ins.2018.02.032).
4. Caspailleur, [source repository](https://github.com/smartFCA/caspailleur).
5. FCApy, [source repository](https://github.com/EgorDudyrev/FCApy).

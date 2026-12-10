# GraphFCA: GraphSAGE over Classical Concept Lattices

This repository contains a course project that combines an inductive GraphSAGE model with Formal Concept Analysis (FCA). The implementation follows the main idea of CLSAGE (Shao et al., 2023), but builds a **classical concept lattice from binarized attributes**, selects a manageable set of concepts, and constructs the concept graph from the lattice's direct Hasse relations.

The project uses the Cleveland subset of the UCI Heart Disease dataset. The goal is to study whether a concept-based graph branch adds useful structure and inspectable explanations to a conventional sample-level graph model. The results are coursework experiments, not a clinically validated predictor.

**Start with the assignment brief:** [HW README](HW%20README.md).  
**Recommended reading order:** this README → Notebooks 01–06 (data and FCA pipeline) → Notebooks 07–10 (models and evaluation).

---

## 1. Assignment coverage

The table maps the homework requirements to the actual implementation. “Completed” means that the corresponding experiment or implementation is present; it does not imply that every possible extension or validation study has been performed.

| Homework requirement | Where it is addressed | Status and scope |
|---|---|---|
| Select a dataset, define the target, describe feature types and binarization | Dataset card; Notebooks 01–02 | **Completed.** Cleveland UCI data, 13 predictors, binary target, missing-value handling, and five binary-context configurations are documented. |
| Compare at least four standard ML methods | Notebooks 07 and 09 | **Completed.** Logistic Regression, RBF SVM, kNN, and Random Forest are evaluated on the same q3 one-hot representation. This is a representation-matched baseline track; a separate baseline on the original mixed-type table is not implemented. |
| Choose suitable metrics and fit/evaluate the neural model | Notebooks 07–10 | **Completed.** Balanced accuracy, F1, precision, recall, ROC-AUC, average precision, and confusion matrices are reported. Neural experiments use five random seeds. |
| Build a CLSAGE-style model using a classical concept lattice | Notebooks 03–07 | **Completed.** The pipeline mines a classical lattice, selects concepts, retains direct Hasse relations, applies beta-based edge pruning, and shares the GraphSAGE encoder between branches. |
| Explore improvements to binarization, concept selection, and architecture | Notebooks 02, 05, 08, and 10 | **Implemented and compared.** Five formal contexts, five concept-selection criteria, k/beta sensitivity, feature ablation, concept-only readout, and additive/concatenative fusion are explored. The experiments do not show a consistent performance gain across all metrics. |
| Prepare a comparative report and presentation | Separate final deliverables | **Prepared separately.** A written report and a 12-slide presentation were produced from the compiled notebook results. They are not currently stored as files in this Git repository. |

### What the implementation demonstrates

- The classical lattice is built from training data, not from validation or outer-test records.
- The selected concept graph is based on direct cover relations of the full lattice; it does not invent shortcut edges between selected concepts.
- Concept attributes, support, and local stability are retained so that concept nodes can be inspected.
- The final architecture includes sample-only GraphSAGE, a concept-only model, CLSAGE with additive fusion, and CLSAGE with concatenation.
- The comparison includes standard ML baselines, sensitivity analysis, feature ablation, a five-context experiment, and an individual prediction explanation.

### What should not be claimed

The project does **not** establish that CLSAGE is uniformly more accurate than GraphSAGE or standard ML. On the outer holdout, kNN has the best balanced accuracy and F1 among the single models, while MLP has the best ROC-AUC and average precision. CLSAGE-concat gives a small improvement in ranking metrics over sample-only GraphSAGE, but its balanced accuracy and F1 are essentially unchanged.

---

## 2. Dataset and prediction target

The experiments use the 303-record Cleveland subset of the [UCI Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease) (DOI: [10.24432/C52P4X](https://doi.org/10.24432/C52P4X)).

- 303 records and 13 input features.
- Original target: *num*, with values from 0 to 4.
- Binary target: 0 means *num = 0* (no disease); 1 means *num > 0* (disease present).
- Class counts: 164 records without disease and 139 with disease.
- Six missing predictor values: four in *ca* and two in *thal*.

The original target is retained for exploratory analysis. The binary target is used for the main classification experiments. The target and any target-derived field are excluded from the formal context and model inputs.

The feature dictionary, missingness, clinical-reference cutpoints, and intended-use caveats are described in [the dataset card](docs/heart_disease_dataset_card.md).

---

## 3. Notebook guide

The notebooks form one ordered workflow. Each notebook has its own Markdown explanations, code, tables, plots, and saved outputs. Run them in numerical order when reproducing the complete analysis.

| Notebook | Purpose and contents | Main output / homework link |
|---|---|---|
| [01 — Heart Disease EDA](notebooks/01_heart_disease_eda.ipynb) | Loads and inspects the Cleveland data; checks target distribution, feature types, missing values, and univariate/target-related patterns. It distinguishes numeric, binary, nominal, and ordinal variables. It also discusses why *ca* and *thal* need special attention: they describe additional diagnostic workup and may not be available at every intended prediction time. | Defines the dataset, target, and preprocessing assumptions. Supports requirement 1. |
| [02 — Binarization](notebooks/02_binarization.ipynb) | Builds five object-by-attribute binary contexts: q3 one-hot, q3 cumulative, q4 one-hot, q4 cumulative, and clinical-reference. Numeric quantile cutpoints are fitted on training records only; nominal features are one-hot encoded; ordinal features use one-hot or cumulative encoding; missing *ca*/*thal* values receive explicit attributes. It checks that train and evaluation matrices share the same attribute schema. | Produces the binary formal contexts used by FCA and the models. Compares alternative discretization strategies. Supports requirements 1 and 5. |
| [03 — Formal Concepts](notebooks/03_formal_concepts.ipynb) | Mines complete classical concept sets with Caspailleur. It inspects concept extents, intents, support, intent size, and delta-stability, and compares lattice sizes across the five contexts. | Establishes the classical lattice B(K) required by the assignment. Supports requirement 4. |
| [04 — Hasse Diagram](notebooks/04_hasse_diagram.ipynb) | Builds and inspects direct cover relations between formal concepts. It distinguishes immediate Hasse edges from transitive subconcept relations and visualizes local, data-derived fragments rather than trying to draw the entire large lattice. | Provides the direct order relations used to construct the concept graph. Supports requirement 4 and the presentation's visual explanation. |
| [05 — Concept Selection](notebooks/05_concept_selection.ipynb) | Compares five concept-selection criteria: support, delta-stability, separation, log-lift, and purity. It reports properties of selected concepts and discusses the trade-off between concept coverage, stability, and label association. The final model's structural selection is label-independent; purity is also examined as a descriptive/criterion comparison, not treated as an independent source of test information. | Defines a manageable, interpretable subset of concepts. Supports requirements 4 and 5. |
| [06 — Concept Graph](notebooks/06_concept_graph.ipynb) | Converts selected concepts and the original direct Hasse relations into a weighted adjacency matrix. Edge direction reflects concept generality; weights are based on conditional support ratios. The notebook applies beta-based density pruning, row normalization, and visual/statistical inspection of the resulting graph. | Produces the concept-graph adjacency used by the concept branch. Supports requirement 4. |
| [07 — GraphSAGE Model](notebooks/07_graphsage_model.ipynb) | Implements the sample-level GraphSAGE branch, concept-level branch, and CLSAGE fusion variants. The same encoder parameters are shared between the two branches. It compares neural variants with Logistic Regression, RBF SVM, kNN, and Random Forest on q3 one-hot attributes. This is the initial model experiment; its settings are not identical to the final configuration in Notebook 09. | Establishes the baseline architecture and four standard ML comparisons. Neural results are reported over five seeds. Supports requirements 2–4. |
| [08 — Sensitivity and Ablation](notebooks/08_sensitivity_ablation.ipynb) | Studies the effect of the number of sample-graph neighbours k and concept-edge threshold beta. It also repeats the comparison after removing *ca* and *thal*, to examine the impact of diagnostic-workup features. | Shows how graph density and feature availability affect results. Supports requirement 5 and the assignment's request for sensitivity analysis. |
| [09 — Final Evaluation](notebooks/09_final_evaluation.ipynb) | Runs the final q3 one-hot comparison on the fixed outer holdout. It compares the four classical methods with MLP, GraphSAGE, concept-only, CLSAGE-add, and CLSAGE-concat; reports single-model and five-seed ensemble metrics; and includes a confusion matrix. It also builds a concept catalogue, decomposes one prediction into sample/concept contributions, and displays a real prediction-linked Hasse fragment (16 nodes and 19 direct edges). | Main comparison table, final model configuration (k = 3, beta = 0.01), ensemble metrics, and individual explanation. Supports requirements 2–4 and 6. |
| [10 — Context Comparison and Interpretability](notebooks/10_context_comparison_interpretability.ipynb) | Compares neural models across all five formal contexts. Logistic Regression and Random Forest are repeated as classical baselines for each context; RBF SVM and kNN are not repeated across all five. The notebook also presents domain-readable concept descriptions, training/validation label rates with Wilson intervals, and a feature-family allocation of concept contributions. The q4 cumulative explanation is an illustrative validation-based example, not a separately confirmed test result. | Compares representations and extends interpretability analysis. Supports requirement 5. |

### Formal-context sizes

The following counts refer to the 242-record outer development partition used for the lattice-size comparison. They are **not** the counts for the 193-record inner model-training subset; mining on a different training subset produces different lattice sizes.

| Formal context | Attributes | Formal concepts | Direct cover edges |
|---|---:|---:|---:|
| q3 one-hot | 37 | 24,306 | 116,169 |
| q3 cumulative | 35 | 18,382 | 86,732 |
| q4 one-hot | 41 | 20,996 | 95,849 |
| q4 cumulative | 39 | 15,984 | 71,911 |
| Clinical-reference | 38 | 23,505 | 111,741 |

The full lattices are too large to visualize as a single readable diagram. Notebook 04 therefore shows local fragments; Notebook 09 shows a prediction-linked fragment from the selected concept graph.

---

## 4. Method in one place

### 4.1 Formal context and concept lattice

A formal context is a binary incidence matrix: rows are objects (patients), columns are attributes, and a value of 1 means that the object has the attribute. A formal concept consists of an **extent** (the objects sharing the concept) and an **intent** (the attributes shared by all objects in that extent).

Caspailleur mines the complete classical concept set and provides the direct order relations. FCApy and NetworkX are used for line-diagram visualisation. See [FCA library notes](docs/fca_libraries.md) for implementation details and the distinction between direct covers and transitive relations.

### 4.2 Concept selection

The selection study compares support, delta-stability, separation, log-lift, and purity. Delta-stability here is Caspailleur's local robustness measure; it must not be described as classical integral concept stability. The final structural selection is independent of class labels and is bounded to keep the graph usable. The selected concepts retain their extents and intents for interpretation.

### 4.3 Sample graph and concept graph

The sample graph is constructed from similarity between binarized patient profiles using a symmetrized cosine k-nearest-neighbour graph. In the inductive setup, a held-out object connects to training objects; held-out nodes do not send messages back into the training graph.

The concept graph is an induced subgraph of the selected vertices under the **original Hasse cover relation**. Only direct cover relations already present in the full lattice are retained; the implementation does not add shortcut edges when intermediate concepts are omitted.

Concept-edge weights encode conditional support ratios between more general and more specific concepts. Beta prunes weaker existing edges to control graph density, and the resulting adjacency is normalized before message passing. This is deterministic weighted aggregation, not stochastic neighbour sampling.

### 4.4 Model branches and fusion

- **GraphSAGE branch:** learns patient embeddings on the sample-similarity graph.
- **Concept branch:** uses the shared GraphSAGE encoder on the concept graph and pools concept embeddings back to a patient when the patient's binary profile contains the concept intent.
- **Concept-only model:** evaluates the contribution of the concept branch without sample-graph fusion.
- **CLSAGE-add:** combines sample and concept embeddings by addition.
- **CLSAGE-concat:** concatenates the two embeddings before classification.

Sharing encoder parameters between the sample and concept branches is part of the required architecture. Concatenation is one of the explored architecture modifications.

---

## 5. Experimental protocol and results

### 5.1 Splits and training

The executed protocol uses one fixed stratified outer split:

- 242 records in the outer development partition;
- 61 records in the outer holdout;
- within development, 193 records for model training and 49 for validation;
- five random seeds for neural models;
- classical baselines use fixed hyperparameters rather than a fully matched, exhaustive tuning budget.

The 49-record validation partition is used both for early stopping and for reporting validation metrics in Notebooks 07, 08, and 10. These scores are development results, not an independent estimate of generalization. The 61-record outer holdout in Notebook 09 has already been inspected and reported. **Do not use it again to select architectures, thresholds, contexts, or hyperparameters.**

### 5.2 Outer-holdout single-model comparison

The following metrics are from the 61-record outer holdout. Neural entries are means across five random seeds; each classical baseline is fitted once. The table is reproduced from Notebook 09.

| Model | Balanced accuracy | F1 | ROC-AUC | Average precision |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.807 | 0.800 | 0.908 | 0.902 |
| RBF SVM | 0.777 | 0.774 | 0.885 | 0.882 |
| kNN | **0.886** | **0.877** | 0.937 | 0.888 |
| Random Forest | 0.823 | 0.814 | 0.934 | 0.932 |
| MLP | 0.857 | 0.850 | **0.947** | **0.943** |
| GraphSAGE | 0.863 | 0.853 | 0.937 | 0.925 |
| Concept-only | 0.858 | 0.853 | 0.936 | 0.934 |
| CLSAGE-add | 0.860 | 0.850 | 0.938 | 0.925 |
| CLSAGE-concat | 0.861 | 0.852 | 0.943 | 0.933 |

Balanced accuracy and F1 capture thresholded classification quality under the moderately imbalanced target. ROC-AUC and average precision assess ranking quality. The results are mixed: kNN leads on balanced accuracy and F1, MLP leads on ROC-AUC and average precision, and CLSAGE-concat gives a small ROC-AUC/AP increase over GraphSAGE without improving its thresholded metrics.

The five-seed CLSAGE-add probability ensemble reaches balanced accuracy 0.871, F1 0.862, ROC-AUC 0.942, and average precision 0.929. The GraphSAGE ensemble has the same balanced accuracy and F1, with ROC-AUC 0.938 and average precision 0.927. These small differences should not be interpreted as statistically established gains on a 61-record holdout.

### 5.3 Sensitivity and context comparison

Notebook 08 varies k and beta and compares the full feature set with a version that excludes *ca* and *thal*. At k = 3, the candidate concept-edge set contains 646 edges; beta = 0.005 retains 224, beta = 0.01 retains 448, and beta = 0.015 retains all 646. The final Notebook 09 configuration is k = 3 and beta = 0.01. Notebook 07 is an earlier exploratory configuration and should not be confused with the final setting.

Notebook 10 compares five formal contexts on the 49-record validation partition. CLSAGE has a slightly higher validation ROC-AUC than GraphSAGE in each context, but the absolute differences are small (approximately 0.003–0.007). The partition is also used for early stopping, so this pattern is exploratory and requires confirmation under a more rigorous evaluation protocol.

---

## 6. Limitations and correct interpretation

1. **Small dataset and single split.** The Cleveland subset has 303 records. The project does not use repeated or nested cross-validation; the single outer holdout is small and has already been inspected.
2. **Validation reuse.** The same 49 validation records are used for early stopping and for the reported validation metrics. They should not be presented as an unbiased final estimate.
3. **Baseline scope.** The four classical algorithms are compared on q3 one-hot attributes. A separate comparison on the original 13-column mixed-type table is still missing. In Notebook 10, only Logistic Regression and Random Forest are repeated across all five contexts.
4. **Hyperparameter budget.** Classical models use documented fixed settings; there is no exhaustive common tuning budget for all classical and neural models.
5. **Concept-adjacency ablation.** A controlled binary-versus-weighted adjacency ablation has not been completed, so the isolated effect of edge weights is not established.
6. **Calibration and utility.** Probability calibration, Brier score, decision-curve analysis, and threshold-specific clinical utility are not evaluated.
7. **External validity.** No independent cohort, temporal validation, or prospective evaluation is available.
8. **Feature timing.** The variables *ca* and *thal* describe additional diagnostic workup. Whether they are available at the intended prediction time must be defined before interpreting the model as a screening system.
9. **Interpretability is not causality.** Concept supports, class proportions, and prediction-level contribution decompositions describe model structure and associations. They are not causal explanations, clinical rules, or individual medical risks. The feature-family allocation in Notebook 10 is a bookkeeping decomposition, not a learned feature-attribution method.

The outer holdout must remain untouched for any further model selection. Additional development should use resampling entirely inside the development data. A confirmatory performance claim requires new independent evaluation data.

---

## 7. Repository map: what every file is for

| Path | Contents |
|---|---|
| [HW README.md](HW%20README.md) | Original homework statement, mandatory architecture changes, grading rubric, typical mistakes, and references. Treat this as the source of the assignment requirements. |
| [docs/heart_disease_dataset_card.md](docs/heart_disease_dataset_card.md) | Dataset source and DOI context, target mapping, feature dictionary, missing values, binarization choices, clinical-reference assumptions, and dataset limitations. |
| [docs/fca_libraries.md](docs/fca_libraries.md) | Why Caspailleur is used for lattice mining, how FCApy/NetworkX are used for diagrams, how to interpret direct Hasse relations and delta-stability, and library licensing notes. |
| [src/graphfca/data/schema.py](src/graphfca/data/schema.py) | Central column definitions for the 13 predictors; groups numeric, binary, nominal, and ordinal fields; implements the original-target to binary-target mapping. |
| [src/graphfca/data/binarization.py](src/graphfca/data/binarization.py) | Reusable formal-context construction: training-fold quantile cutpoints, clinical-reference cutpoints, numeric bins, binary and nominal attributes, ordinal one-hot/cumulative encodings, and missing-value indicators. |
| [src/graphfca/__init__.py](src/graphfca/__init__.py) | Root package marker for GraphFCA. |
| [src/graphfca/data/__init__.py](src/graphfca/data/__init__.py) | Package marker for data preparation and formal-context utilities. |
| [requirements.txt](requirements.txt) | Python packages needed to run the notebooks and FCA/GraphSAGE experiments. |
| [.gitignore](.gitignore) | Excludes Python bytecode, notebook checkpoints, and local virtual environments. |
| [.gitattributes](.gitattributes) | Enables automatic text-file detection and line-ending normalization. |

### Source-code boundary

The core experimental workflow is intentionally notebook-led. The reusable code extracted from the notebooks is limited to dataset schema and formal-context construction. Lattice mining, concept selection, graph assembly, model training, evaluation, and visual explanations are presented in their corresponding notebooks so the full reasoning and outputs remain visible in one place.

---

## 8. Running the project

Use Python 3.10 or newer.

1. Create and activate a virtual environment.
2. Install dependencies with *pip install -r requirements.txt*.
3. Start JupyterLab with *jupyter lab*.
4. Open the notebooks directory and run notebooks 01–10 in order, starting from the repository root.

The first notebook loads the Cleveland dataset via the UCI dataset interface. Quantile cutpoints and all data-dependent formal-context transformations must be fitted on the relevant training partition and then reused for validation/holdout records. Do not rebuild the lattice using validation or outer-holdout objects.

The notebooks contain saved outputs from the completed experiments, so the results and plots can be inspected without rerunning model training.

---

## 9. References

1. Shao, M., Hu, Z., Wu, W., and Liu, H. (2023). [Graph neural networks induced by concept lattices for classification](https://doi.org/10.1016/j.ijar.2023.01.001). *International Journal of Approximate Reasoning*, 154, 262–276.
2. Hamilton, W., Ying, Z., and Leskovec, J. (2017). [Inductive Representation Learning on Large Graphs](https://proceedings.neurips.cc/paper/2017/file/5dd9db5e033da9c6fb5ba83c7a7ebea9-Paper.pdf).
3. Kuznetsov, S. O., and Makhalova, T. (2018). [On interestingness measures of formal concepts](https://doi.org/10.1016/j.ins.2018.02.032). *Information Sciences*, 442, 202–219.
4. Caspailleur: [source repository](https://github.com/smartFCA/caspailleur) and [PyPI package](https://pypi.org/project/caspailleur/).
5. FCApy: [source repository](https://github.com/EgorDudyrev/FCApy) and [documentation](https://fcapy.readthedocs.io/en/latest/).
6. UCI Machine Learning Repository: [Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease).

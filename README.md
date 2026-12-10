# GraphFCA: GraphSAGE and Formal Concept Analysis

Course project on combining GraphSAGE with Formal Concept Analysis (FCA). The model uses a classical concept lattice built from binarized patient records. A selected subset of concepts forms a second graph branch, which shares GraphSAGE parameters with the patient graph branch.

The experiments use the Cleveland subset of the UCI Heart Disease dataset. This is a small retrospective benchmark, not a clinically validated prediction system.

The original assignment is in [HW README](HW%20README.md).

## Assignment requirements

| Requirement | Implementation | Status |
|---|---|---|
| Choose a dataset, define the target and describe binarization | Dataset card, Notebooks 01-02 | Completed. The project uses 13 predictors and five binary-context configurations. |
| Compare at least four standard ML methods | Notebooks 07 and 09 | Completed. Logistic Regression, RBF SVM, kNN and Random Forest are compared on q3 one-hot attributes. A separate baseline on the original mixed-type table is not included. |
| Select metrics and evaluate the neural model | Notebooks 07-10 | Completed. Balanced accuracy, F1, precision, recall, ROC-AUC, average precision and confusion matrices are reported. Neural models use five random seeds. |
| Build CLSAGE using a classical concept lattice | Notebooks 03-07 | Completed. The pipeline mines the lattice, selects concepts, keeps direct Hasse edges, prunes the concept graph by beta and shares the GraphSAGE encoder between branches. |
| Explore binarization, concept selection and architecture changes | Notebooks 02, 05, 08 and 10 | Completed as experiments. Five contexts, five selection criteria, k/beta sensitivity, feature ablation, concept-only readout and two fusion variants are compared. |
| Prepare a report and presentation | Separate deliverables | Prepared from the compiled notebook results. The report and 12-slide presentation are not stored in this repository. |

The project meets the main implementation requirements. It does not show that CLSAGE consistently outperforms the baselines. On the outer holdout, kNN has the highest balanced accuracy and F1 among single models. MLP has the highest ROC-AUC and average precision. CLSAGE-concat has slightly higher ranking metrics than GraphSAGE, while their balanced accuracy and F1 are almost the same.

## Dataset

The project uses 303 records from the [Cleveland subset of the UCI Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease), DOI [10.24432/C52P4X](https://doi.org/10.24432/C52P4X).

- 13 input features.
- Original target num has values from 0 to 4.
- Binary target: num = 0 means no disease; num > 0 means disease present.
- Class counts: 164 without disease and 139 with disease.
- Missing values: four in ca and two in thal.

The original target is retained for EDA. It and any target-derived field are excluded from the formal context and model inputs.

See [the dataset card](docs/heart_disease_dataset_card.md) for the feature dictionary, missing values, binning rules and limitations.

## Notebooks

Run the notebooks in numerical order. Each contains the code, explanations and saved outputs for its part of the experiment.

| Notebook | Contents |
|---|---|
| [01 - Heart Disease EDA](notebooks/01_heart_disease_eda.ipynb) | Loads the Cleveland data. Examines target distribution, feature types, missing values, numeric distributions and relationships with the target. Discusses the timing of ca and thal, which describe additional diagnostic tests. |
| [02 - Binarization](notebooks/02_binarization.ipynb) | Builds five formal contexts: q3 one-hot, q3 cumulative, q4 one-hot, q4 cumulative and clinical-reference. Fits quantile boundaries on training data, encodes nominal and ordinal features, and adds missing-value attributes. |
| [03 - Formal Concepts](notebooks/03_formal_concepts.ipynb) | Mines the complete classical concept sets with Caspailleur. Reports extents, intents, support, intent size, delta-stability, concept counts and cover-edge counts. |
| [04 - Hasse Diagram](notebooks/04_hasse_diagram.ipynb) | Checks direct cover relations and visualizes local fragments of the full lattices. The full lattices are too large to plot clearly. |
| [05 - Concept Selection](notebooks/05_concept_selection.ipynb) | Compares support, delta-stability, separation, log-lift and purity as concept-selection criteria. Examines selected concepts and the resulting subgraphs. |
| [06 - Concept Graph](notebooks/06_concept_graph.ipynb) | Builds a weighted adjacency matrix from selected concepts and their original Hasse cover relations. Applies beta pruning and row normalization. |
| [07 - GraphSAGE Model](notebooks/07_graphsage_model.ipynb) | Implements the patient graph branch, concept branch and CLSAGE fusion variants. Compares them with Logistic Regression, RBF SVM, kNN and Random Forest on q3 one-hot attributes. This is an earlier experiment; its settings differ from Notebook 09. |
| [08 - Sensitivity and Ablation](notebooks/08_sensitivity_ablation.ipynb) | Varies the patient-graph neighbour count k and concept-edge threshold beta. Compares results with and without ca and thal. |
| [09 - Final Evaluation](notebooks/09_final_evaluation.ipynb) | Evaluates q3 one-hot models on the 61-record outer holdout. Reports classical and neural baselines, five-seed results, a confusion matrix, a concept catalogue, one prediction decomposition and a prediction-linked Hasse fragment with 16 nodes and 19 edges. |
| [10 - Context Comparison and Interpretability](notebooks/10_context_comparison_interpretability.ipynb) | Compares neural models across all five contexts. Logistic Regression and Random Forest are also compared across contexts. Includes readable concept descriptions, label-rate summaries and a decomposition of concept contributions. |

### Formal-context sizes

These counts are from the 242-record outer development partition. Lattices mined from the 193-record inner-training partition have different sizes.

| Context | Attributes | Formal concepts | Direct cover edges |
|---|---:|---:|---:|
| q3 one-hot | 37 | 24,306 | 116,169 |
| q3 cumulative | 35 | 18,382 | 86,732 |
| q4 one-hot | 41 | 20,996 | 95,849 |
| q4 cumulative | 39 | 15,984 | 71,911 |
| Clinical-reference | 38 | 23,505 | 111,741 |

## Method

### Formal concepts

A formal context is a binary matrix. Rows represent patients, columns represent attributes, and a value of 1 indicates that a patient has the attribute. A formal concept consists of an extent (the records sharing the concept) and an intent (the attributes common to those records).

Caspailleur mines the complete concept set and supplies the direct order relations. FCApy and NetworkX are used for diagrams. See [FCA library notes](docs/fca_libraries.md) for details.

### Concept selection

Notebook 05 compares five criteria: support, delta-stability, separation, log-lift and purity. Delta-stability is Caspailleur's local support-drop measure. It is not the same as classical formal-concept stability.

The structural selection used in the final model does not use class labels. Purity is examined separately as a label-dependent measure and is calculated from training labels only.

### Graphs and model

The patient graph is a symmetrized cosine k-nearest-neighbour graph built from binary patient profiles. A held-out patient connects to training nodes and does not send messages back into the training graph.

The concept graph keeps only direct Hasse cover relations between selected concepts. It does not add shortcut edges when intermediate concepts are removed. Edge weights use conditional support ratios. The beta parameter removes weaker edges, and the adjacency is normalized before message passing.

The model has two branches:

- GraphSAGE encodes patients on the cosine-similarity graph.
- The concept branch uses the same GraphSAGE encoder on the concept graph. Concept embeddings are pooled for each patient when the patient's binary profile contains the concept intent.

Three variants are compared: concept-only, CLSAGE-add and CLSAGE-concat. The latter combines sample and concept embeddings by concatenation.

## Evaluation and results

The experiments use one fixed stratified split:

- 242 records in the outer development partition.
- 61 records in the outer holdout.
- 193 records for model training and concept mining within the development partition.
- 49 records for validation.
- Five random seeds for neural models.

The 49-record validation set is used both for early stopping and for reporting validation metrics in Notebooks 07, 08 and 10. Those metrics are exploratory. The 61-record outer holdout in Notebook 09 has already been inspected. Do not use it for further model selection.

### Outer-holdout results

Neural metrics below are means across five seeds. Each classical baseline is fitted once.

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

The five-seed CLSAGE-add ensemble has balanced accuracy 0.871, F1 0.862, ROC-AUC 0.942 and average precision 0.929. The GraphSAGE ensemble has the same balanced accuracy and F1, with ROC-AUC 0.938 and average precision 0.927.

These differences are small and come from a 61-record holdout. They do not establish a statistically reliable performance gain.

### Sensitivity analysis

Notebook 08 varies k and beta. With k = 3, the candidate concept graph has 646 edges. Beta values of 0.005, 0.01 and 0.015 retain 224, 448 and 646 edges, respectively. Notebook 09 uses k = 3 and beta = 0.01.

The feature ablation compares the full input with a version that excludes ca and thal. The results vary by model and metric. These variables describe additional diagnostic workup, so their availability depends on the intended prediction time.

Notebook 10 compares five contexts on the 49-record validation set. CLSAGE has slightly higher validation ROC-AUC than GraphSAGE in each context, with differences of about 0.003-0.007. The same validation records are used for early stopping, so this comparison is exploratory.

## Limitations

- The dataset has 303 records. The outer holdout contains only 61 records.
- Validation metrics are reported on the same 49 records used for early stopping.
- The four classical baselines use q3 one-hot features. There is no separate comparison on the original 13-column mixed-type table.
- Notebook 10 repeats only Logistic Regression and Random Forest across all five contexts. RBF SVM and kNN are not repeated for every context.
- Classical model hyperparameters are fixed. They were not tuned with the same search budget as the neural models.
- A controlled comparison of binary and weighted concept adjacency has not been completed.
- Calibration, Brier score and clinical utility at a prespecified threshold have not been evaluated.
- There is no independent external cohort, temporal validation or prospective evaluation.
- ca and thal describe additional diagnostic investigations. The intended prediction time must be defined before deciding whether these features are appropriate.
- Concept supports and class proportions describe the dataset. They are not causal effects, clinical rules or calibrated individual risks. The contribution allocation in Notebook 10 is a bookkeeping decomposition, not a learned feature-attribution method.

Use the development data for any further experiments. The outer holdout has already been used. Confirmatory performance claims require new independent data.

## Other project files

| File | Contents |
|---|---|
| [HW README.md](HW%20README.md) | Original assignment, required architecture changes, grading criteria and references. |
| [docs/heart_disease_dataset_card.md](docs/heart_disease_dataset_card.md) | Dataset source, target, feature definitions, missing values, binarization and limitations. |
| [docs/fca_libraries.md](docs/fca_libraries.md) | FCA libraries, returned concept fields, Hasse relations, stability terminology and licensing notes. |
| [src/graphfca/data/schema.py](src/graphfca/data/schema.py) | Names and groups of input columns, target column and binary-target conversion. |
| [src/graphfca/data/binarization.py](src/graphfca/data/binarization.py) | Reusable code for quantile cutpoints, clinical-reference cutpoints and formal-context construction. |
| [src/graphfca/__init__.py](src/graphfca/__init__.py) | Package marker. |
| [src/graphfca/data/__init__.py](src/graphfca/data/__init__.py) | Package marker for data utilities. |
| [requirements.txt](requirements.txt) | Python dependencies for the notebooks and models. |
| [.gitignore](.gitignore) | Files and directories excluded from Git. |
| [.gitattributes](.gitattributes) | Text-file and line-ending settings. |

The experimental workflow is kept in notebooks so that code, intermediate results and explanations can be read together. The reusable Python modules contain the shared schema and binarization functions.

## Running the notebooks

Use Python 3.10 or newer.

1. Create and activate a virtual environment.
2. Install dependencies with pip install -r requirements.txt.
3. Start JupyterLab with jupyter lab.
4. Open the notebooks from the repository root and run them in order.

Notebook outputs from the completed experiments are saved in the files. Model training does not need to be rerun just to inspect the results.

## References

1. Shao, M., Hu, Z., Wu, W., and Liu, H. (2023). [Graph neural networks induced by concept lattices for classification](https://doi.org/10.1016/j.ijar.2023.01.001). *International Journal of Approximate Reasoning*, 154, 262-276.
2. Hamilton, W., Ying, Z., and Leskovec, J. (2017). [Inductive Representation Learning on Large Graphs](https://proceedings.neurips.cc/paper/2017/file/5dd9db5e033da9c6fb5ba83c7a7ebea9-Paper.pdf).
3. Kuznetsov, S. O., and Makhalova, T. (2018). [On interestingness measures of formal concepts](https://doi.org/10.1016/j.ins.2018.02.032). *Information Sciences*, 442, 202-219.
4. Caspailleur: [source repository](https://github.com/smartFCA/caspailleur) and [PyPI package](https://pypi.org/project/caspailleur/).
5. FCApy: [source repository](https://github.com/EgorDudyrev/FCApy) and [documentation](https://fcapy.readthedocs.io/en/latest/).
6. UCI Machine Learning Repository: [Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease).

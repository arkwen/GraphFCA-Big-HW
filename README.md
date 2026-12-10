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

- Dataset selected and inspected
- Exploratory data analysis completed
- Five binary-context configurations implemented and compared
- Caspailleur used for concept mining and direct lattice relations
- FCApy used for local Hasse-diagram visualisation
- Concept support, intent sizes, delta-stability and training-set purity inspected
- Concept-selection strategies compared: support, delta-stability, separation, log-lift and purity
- Weighted concept adjacency and beta-based density pruning implemented
- GraphSAGE and shared two-branch concept model added
- Classical and graph-based baselines compared; the concept branch is evaluated for both predictive value and interpretability
- Sensitivity analysis and feature ablation added
- Final outer-test evaluation and concept-level prediction explanations added
- Five-context validation comparison and domain-readable clinical concept explanations added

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
- Fit binning thresholds on the training fold only.
- Build the formal context, concept lattice and concept graph from training records only.
- Keep the test records out of concept selection.
- Use the same inner validation split for all models being compared.
- Report results as benchmark experiments. This dataset is not a clinical validation set.
- Interpret concept-level label proportions as descriptive associations, not clinical rules or individual risks.
- Restrict predictors to information available at the intended decision point; treat post-diagnostic variables with explicit caution.
- Do not claim clinical readiness without independent external and prospective evaluation.

## References

1. Shao et al. (2023), [Graph neural networks induced by concept lattices for classification](https://doi.org/10.1016/j.ijar.2023.01.001).
2. Hamilton et al. (2017), [Inductive Representation Learning on Large Graphs](https://proceedings.neurips.cc/paper/2017/file/5dd9db5e033da9c6fb5ba83c7a7ebea9-Paper.pdf).
3. Kuznetsov and Makhalova (2018), [On interestingness measures of formal concepts](https://doi.org/10.1016/j.ins.2018.02.032).
4. Caspailleur, [source repository](https://github.com/smartFCA/caspailleur).
5. FCApy, [source repository](https://github.com/EgorDudyrev/FCApy).

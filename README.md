# GraphFCA

Course project on combining GraphSAGE with Formal Concept Analysis (FCA).

The implementation follows the CLSAGE idea from Shao et al. (2023). The concept graph is built from a classical concept lattice over a binary formal context. The project also compares several concept selection measures.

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
- Feature definitions and missing values documented
- Reusable binary-context builder implemented
- Quantile, ordinal and clinical-reference encodings compared in a notebook
- Exact In-Close2 concept enumeration implemented and checked on small contexts
- Hasse diagram construction implemented and checked against a pairwise reference
- Caspailleur added for library-based concept mining and cover-relation validation
- FCApy added for lattice-fragment visualisation
- Concept selection and CLSAGE graph construction are the next steps

## Project structure

```text
.
├── docs/
│   ├── fca_libraries.md
│   ├── formal_concept_enumeration.md
│   ├── hasse_diagram.md
│   └── heart_disease_dataset_card.md
├── notebooks/
│   ├── 01_heart_disease_eda.ipynb
│   ├── 02_binarization.ipynb
│   ├── 03_formal_concepts.ipynb
│   └── 04_hasse_diagram.ipynb
├── src/
│   └── graphfca/
│       ├── data/
│       │   ├── binarization.py
│       │   └── schema.py
│       └── fca/
│           ├── __init__.py
│           ├── hasse.py
│           └── inclose.py
├── tests/
│   ├── test_binarization.py
│   ├── test_inclose.py
│   └── test_hasse.py
├── HW README.md
├── README.md
└── requirements.txt
```

## Setup

Use Python 3.10 or newer.

```bash
pip install -r requirements.txt
jupyter lab
```

Run the notebooks from the repository root. The notebooks load the dataset from UCI using `ucimlrepo`. The FCA library comparison and lattice visualisation in notebook 04 require the additional dependencies listed in `requirements.txt`.

Run the test suite with:

```bash
pytest
```

## Experiment rules

- Do not use `num` or the derived binary target as an input feature.
- Fit imputers, scalers and binning thresholds on the training fold only.
- Build the formal context, concept lattice and concept graph from training records only.
- Keep the test records out of concept selection.
- Use the same cross-validation splits for all models.
- Report the results as benchmark experiments. This dataset is not a clinical validation set.

## References

1. Shao et al. (2023), [Graph neural networks induced by concept lattices for classification](https://doi.org/10.1016/j.ijar.2023.01.001).
2. Hamilton et al. (2017), [Inductive Representation Learning on Large Graphs](https://proceedings.neurips.cc/paper/2017/file/5dd9db5e033da9c6fb5ba83c7a7ebea9-Paper.pdf).
3. Kuznetsov and Makhalova (2018), [On interestingness measures of formal concepts](https://doi.org/10.1016/j.ins.2018.02.032).
4. Andrews (2011), [In-Close2, a High Performance Formal Concept Miner](https://shura.shu.ac.uk/5068/).

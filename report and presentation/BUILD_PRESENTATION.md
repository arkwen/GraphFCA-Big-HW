# Building the GraphFCA presentation

The presentation builder replaces `report and presentation/GraphFCA_Presentation.pptx`.

## Steps

1. Install project dependencies from the repository root:

   ```bash
   pip install -r requirements.txt
   ```

2. Open `notebooks/09_final_evaluation.ipynb` and run it from the beginning. The last cell exports two figures from the objects already constructed in the notebook:
   - `report and presentation/assets/patient_knn_local.png`
   - `report and presentation/assets/concept_hasse_fragment.png`

   The first is the held-out test patient's actual 3-nearest-neighbour graph. The second is the prediction-linked local fragment of the selected concept Hasse graph.

3. From the repository root, run:

   ```bash
   python make_graphfca_presentation.py
   ```

The script creates the 10-slide English deck and writes LaTeX-rendered formulas as transparent PNGs in the same `assets` directory.

The notebook uses the existing final evaluation split and five fixed initialisation seeds. Re-running the entire notebook retrains the models; the graph export cell itself only uses the objects already created by preceding cells.

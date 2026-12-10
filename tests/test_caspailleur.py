import caspailleur as csp
import numpy as np
import pandas as pd


CONCEPT_COLUMNS = [
    "extent",
    "intent",
    "support",
    "previous_concepts",
    "next_concepts",
]


def test_small_context_returns_complete_lattice_and_cover_edges():
    context = pd.DataFrame(
        [[1, 0], [0, 1]],
        index=["g1", "g2"],
        columns=["m1", "m2"],
        dtype=bool,
    )

    concepts = csp.mine_concepts(
        context,
        to_compute=CONCEPT_COLUMNS,
    )

    assert len(concepts) == 4

    top_ids = [
        concept_id
        for concept_id, row in concepts.iterrows()
        if len(row["extent"]) == 2
    ]
    bottom_ids = [
        concept_id
        for concept_id, row in concepts.iterrows()
        if len(row["intent"]) == 2
    ]

    assert len(top_ids) == 1
    assert len(bottom_ids) == 1

    edges = {
        (int(concept_id), int(child_id))
        for concept_id, row in concepts.iterrows()
        for child_id in row["previous_concepts"]
    }
    assert len(edges) == 4

    for upper_id, lower_id in edges:
        upper = concepts.loc[upper_id]
        lower = concepts.loc[lower_id]
        assert set(lower["extent"]).issubset(set(upper["extent"]))
        assert set(upper["intent"]).issubset(set(lower["intent"]))


def test_random_contexts_have_one_top_and_one_bottom():
    for n_objects in range(2, 5):
        for n_attributes in range(2, 5):
            rng = np.random.default_rng(31 * n_objects + 17 * n_attributes)
            context = pd.DataFrame(
                rng.integers(
                    0,
                    2,
                    size=(n_objects, n_attributes),
                    dtype=np.uint8,
                ).astype(bool),
                index=[f"g{i}" for i in range(n_objects)],
                columns=[f"m{i}" for i in range(n_attributes)],
            )
            concepts = csp.mine_concepts(
                context,
                to_compute=CONCEPT_COLUMNS,
            )

            top_ids = [
                concept_id
                for concept_id, row in concepts.iterrows()
                if len(row["extent"]) == n_objects
            ]
            bottom_ids = [
                concept_id
                for concept_id, row in concepts.iterrows()
                if len(row["intent"]) == n_attributes
            ]

            assert len(top_ids) == 1
            assert len(bottom_ids) == 1

            for concept_id, row in concepts.iterrows():
                for child_id in row["previous_concepts"]:
                    child = concepts.loc[child_id]
                    assert len(child["extent"]) < len(row["extent"])
                    assert set(child["extent"]).issubset(set(row["extent"]))
                    assert set(row["intent"]).issubset(set(child["intent"]))

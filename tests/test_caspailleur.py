import numpy as np
import pandas as pd
import caspailleur as csp

from graphfca.fca.hasse import build_hasse_diagram
from graphfca.fca.inclose import bitset_indices, enumerate_formal_concepts


def _custom_concept_pairs(context, concepts):
    pairs = {}
    for concept_id, concept in enumerate(concepts):
        extent = frozenset(
            map(
                str,
                context.index.take(list(bitset_indices(concept.extent_bits))),
            )
        )
        intent = frozenset(
            map(
                str,
                context.columns.take(list(bitset_indices(concept.intent_bits))),
            )
        )
        pairs[(extent, intent)] = concept_id
    return pairs


def _compare_with_caspailleur(context):
    custom_concepts = enumerate_formal_concepts(context)
    custom_diagram = build_hasse_diagram(custom_concepts, context)

    library_concepts = csp.mine_concepts(
        context.astype(bool),
        to_compute=["extent", "intent", "previous_concepts"],
    )

    custom_id_by_pair = _custom_concept_pairs(context, custom_concepts)
    library_id_to_custom_id = {}
    library_pairs = set()

    for library_id, row in library_concepts.iterrows():
        pair = (frozenset(row["extent"]), frozenset(row["intent"]))
        library_pairs.add(pair)
        library_id_to_custom_id[int(library_id)] = custom_id_by_pair[pair]

    library_edges = set()
    for library_id, row in library_concepts.iterrows():
        upper_id = library_id_to_custom_id[int(library_id)]
        for child_library_id in row["previous_concepts"]:
            lower_id = library_id_to_custom_id[int(child_library_id)]
            library_edges.add((upper_id, lower_id))

    assert library_pairs == set(custom_id_by_pair)
    assert library_edges == set(custom_diagram.edges)


def test_caspailleur_matches_inclose_and_hasse_on_known_context():
    context = pd.DataFrame(
        [
            [1, 1, 0],
            [1, 0, 1],
            [0, 1, 1],
            [1, 1, 1],
        ],
        index=["g1", "g2", "g3", "g4"],
        columns=["m1", "m2", "m3"],
        dtype="uint8",
    )

    _compare_with_caspailleur(context)


def test_caspailleur_matches_on_small_random_contexts():
    for n_objects in range(2, 5):
        for n_attributes in range(2, 5):
            for seed in range(3):
                rng = np.random.default_rng(
                    seed + 13 * n_objects + 29 * n_attributes
                )
                context = pd.DataFrame(
                    rng.integers(
                        0,
                        2,
                        size=(n_objects, n_attributes),
                        dtype=np.uint8,
                    ),
                    index=[f"g{i}" for i in range(n_objects)],
                    columns=[f"m{i}" for i in range(n_attributes)],
                )
                _compare_with_caspailleur(context)

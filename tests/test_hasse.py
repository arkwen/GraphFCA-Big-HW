import numpy as np
import pytest

from graphfca.fca.hasse import (
    HasseDiagramBuildLimitError,
    build_hasse_diagram,
)
from graphfca.fca.inclose import enumerate_formal_concepts


def _is_subset(left, right):
    return (left & right) == left


def brute_force_hasse_edges(concepts):
    """Reference cover relation using all concept pairs and intermediates."""
    edges = set()

    for upper_id, upper in enumerate(concepts):
        for lower_id, lower in enumerate(concepts):
            if upper_id == lower_id:
                continue

            if not _is_subset(lower.extent_bits, upper.extent_bits):
                continue
            if not _is_subset(upper.intent_bits, lower.intent_bits):
                continue

            has_intermediate = False
            for middle_id, middle in enumerate(concepts):
                if middle_id in {upper_id, lower_id}:
                    continue

                lower_below_middle = (
                    _is_subset(lower.extent_bits, middle.extent_bits)
                    and _is_subset(middle.intent_bits, lower.intent_bits)
                )
                middle_below_upper = (
                    _is_subset(middle.extent_bits, upper.extent_bits)
                    and _is_subset(upper.intent_bits, middle.intent_bits)
                )
                if lower_below_middle and middle_below_upper:
                    has_intermediate = True
                    break

            if not has_intermediate:
                edges.add((upper_id, lower_id))

    return edges


def test_diamond_context_has_four_cover_edges():
    context = np.array([[1, 0], [0, 1]], dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)
    diagram = build_hasse_diagram(concepts, context)

    assert len(concepts) == 4
    assert set(diagram.edges) == brute_force_hasse_edges(concepts)
    assert diagram.n_edges == 4


def test_all_zero_context_has_one_edge():
    context = np.zeros((3, 2), dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)
    diagram = build_hasse_diagram(concepts, context)

    assert diagram.n_concepts == 2
    assert diagram.n_edges == 1


def test_all_one_context_has_one_node_and_no_edges():
    context = np.ones((3, 2), dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)
    diagram = build_hasse_diagram(concepts, context)

    assert diagram.n_concepts == 1
    assert diagram.edges == ()


def test_random_small_contexts_match_pairwise_reference():
    for n_objects in range(1, 5):
        for n_attributes in range(1, 6):
            for seed in range(8):
                rng = np.random.default_rng(
                    seed + 19 * n_objects + 37 * n_attributes
                )
                context = rng.integers(
                    0, 2, size=(n_objects, n_attributes), dtype=np.uint8
                )
                concepts = enumerate_formal_concepts(context)
                diagram = build_hasse_diagram(concepts, context)

                assert set(diagram.edges) == brute_force_hasse_edges(concepts)


def test_edges_are_directed_from_superconcept_to_subconcept():
    context = np.array(
        [[1, 1, 0], [1, 0, 1], [0, 1, 1]],
        dtype=np.uint8,
    )
    concepts = enumerate_formal_concepts(context)
    diagram = build_hasse_diagram(concepts, context)

    for upper_id, lower_id in diagram.edges:
        upper = concepts[upper_id]
        lower = concepts[lower_id]
        assert _is_subset(lower.extent_bits, upper.extent_bits)
        assert _is_subset(upper.intent_bits, lower.intent_bits)
        assert upper.extent_bits != lower.extent_bits


def test_neighbor_lists_match_edge_orientation():
    context = np.array([[1, 0], [0, 1]], dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)
    diagram = build_hasse_diagram(concepts, context)

    for upper_id, lower_id in diagram.edges:
        assert lower_id in diagram.lower_neighbors[upper_id]
        assert upper_id in diagram.upper_neighbors[lower_id]


def test_incomplete_concept_collection_is_rejected():
    context = np.array([[1, 0], [0, 1]], dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)

    with pytest.raises(ValueError, match="incomplete"):
        build_hasse_diagram(concepts[:1], context)


def test_invalid_context_is_rejected():
    context = np.ones((2, 2), dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)

    with pytest.raises(ValueError, match="binary"):
        build_hasse_diagram(concepts, np.array([[1, 2], [0, 1]]))


def test_time_limit_is_validated():
    context = np.ones((2, 2), dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)

    with pytest.raises(ValueError, match="max_seconds"):
        build_hasse_diagram(concepts, context, max_seconds=0)


def test_time_limit_raises_without_returning_partial_diagram():
    context = np.array([[1, 0], [0, 1]], dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)

    with pytest.raises(HasseDiagramBuildLimitError):
        build_hasse_diagram(concepts, context, max_seconds=1e-12)



def test_collection_with_only_top_and_bottom_is_rejected():
    context = np.array([[1, 0], [0, 1]], dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)
    all_objects = (1 << context.shape[0]) - 1
    all_attributes = (1 << context.shape[1]) - 1
    top = next(concept for concept in concepts if concept.extent_bits == all_objects)
    bottom = next(
        concept for concept in concepts if concept.intent_bits == all_attributes
    )
    selected = [top, bottom]

    with pytest.raises(ValueError, match="incomplete"):
        build_hasse_diagram(selected, context)

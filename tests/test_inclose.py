import numpy as np
import pytest

from graphfca.fca.inclose import (
    ConceptEnumerationLimitError,
    bitset_indices,
    enumerate_formal_concepts,
)


def brute_force_concepts(context):
    matrix = np.asarray(context, dtype=bool)
    n_objects, n_attributes = matrix.shape
    concepts = set()

    for intent_mask in range(1 << n_attributes):
        extent = tuple(
            obj for obj in range(n_objects)
            if all(
                matrix[obj, attr]
                for attr in range(n_attributes)
                if intent_mask & (1 << attr)
            )
        )
        intent = tuple(
            attr for attr in range(n_attributes)
            if all(matrix[obj, attr] for obj in extent)
        )
        concepts.add((extent, intent))

    return concepts


def unpack_concepts(concepts):
    return {
        (
            tuple(bitset_indices(concept.extent_bits)),
            tuple(bitset_indices(concept.intent_bits)),
        )
        for concept in concepts
    }


def test_known_context_matches_brute_force():
    context = np.array([[1, 1, 0], [1, 0, 1], [0, 1, 1]], dtype=np.uint8)
    assert unpack_concepts(enumerate_formal_concepts(context)) == brute_force_concepts(context)


def test_all_zero_context_has_two_concepts():
    context = np.zeros((4, 3), dtype=np.uint8)
    concepts = enumerate_formal_concepts(context)
    assert unpack_concepts(concepts) == {
        ((0, 1, 2, 3), ()),
        ((), (0, 1, 2)),
    }


def test_all_one_context_has_one_concept():
    context = np.ones((4, 3), dtype=np.uint8)
    assert unpack_concepts(enumerate_formal_concepts(context)) == {
        ((0, 1, 2, 3), (0, 1, 2))
    }


def test_random_small_contexts_match_brute_force():
    for n_objects in range(1, 5):
        for n_attributes in range(1, 7):
            for seed in range(10):
                rng = np.random.default_rng(seed + 17 * n_objects + 31 * n_attributes)
                context = rng.integers(0, 2, size=(n_objects, n_attributes), dtype=np.uint8)
                assert unpack_concepts(enumerate_formal_concepts(context)) == brute_force_concepts(context)


def test_concept_limit_raises_instead_of_returning_partial_result():
    context = np.array([[1, 0, 1], [0, 1, 1], [1, 1, 0]], dtype=np.uint8)
    with pytest.raises(ConceptEnumerationLimitError) as error:
        enumerate_formal_concepts(context, max_concepts=1)

    assert error.value.limit_name == "concept"
    assert error.value.concepts_found == 1


def test_time_limit_is_validated():
    with pytest.raises(ValueError, match="max_seconds"):
        enumerate_formal_concepts(np.ones((2, 2), dtype=np.uint8), max_seconds=0)


@pytest.mark.parametrize(
    "context",
    [
        np.array([1, 0, 1]),
        np.array([[1, 2], [0, 1]]),
        np.array([[1, np.nan], [0, 1]]),
        np.empty((0, 2)),
        np.empty((2, 0)),
    ],
)
def test_invalid_contexts_are_rejected(context):
    with pytest.raises(ValueError):
        enumerate_formal_concepts(context)


def test_bitset_indices_returns_sorted_positions():
    assert list(bitset_indices(0b1011010)) == [1, 3, 4, 6]

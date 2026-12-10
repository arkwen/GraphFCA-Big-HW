"""Build the Hasse diagram of a complete formal concept lattice."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from numbers import Real
from time import monotonic
from typing import Sequence

import numpy as np

from .inclose import FormalConcept


class HasseDiagramBuildLimitError(RuntimeError):
    """Raised when Hasse-diagram construction exceeds its time limit."""

    def __init__(self, limit_seconds: float, concepts_processed: int):
        self.limit_seconds = limit_seconds
        self.concepts_processed = concepts_processed
        super().__init__(
            f"Hasse construction time limit ({limit_seconds}) reached "
            f"after {concepts_processed} concepts"
        )


@dataclass(frozen=True, slots=True)
class HasseDiagram:
    """A directed Hasse diagram with edges from superconcepts to subconcepts.

    Node identifiers are positions in the concept sequence supplied to
    :func:`build_hasse_diagram`. Each edge `(upper, lower)` is a cover
    relation: there is no concept strictly between its endpoints.
    """

    n_concepts: int
    edges: tuple[tuple[int, int], ...]

    @property
    def n_edges(self) -> int:
        return len(self.edges)

    @property
    def lower_neighbors(self) -> tuple[tuple[int, ...], ...]:
        """Return the immediate subconcepts of each node."""
        neighbors = [[] for _ in range(self.n_concepts)]
        for upper, lower in self.edges:
            neighbors[upper].append(lower)
        return tuple(tuple(sorted(items)) for items in neighbors)

    @property
    def upper_neighbors(self) -> tuple[tuple[int, ...], ...]:
        """Return the immediate superconcepts of each node."""
        neighbors = [[] for _ in range(self.n_concepts)]
        for upper, lower in self.edges:
            neighbors[lower].append(upper)
        return tuple(tuple(sorted(items)) for items in neighbors)


def _validate_context(context: object) -> np.ndarray:
    matrix = np.asarray(context)

    if matrix.ndim != 2:
        raise ValueError("context must be a two-dimensional matrix")
    if matrix.shape[0] == 0 or matrix.shape[1] == 0:
        raise ValueError("context must contain at least one object and attribute")
    if not np.isin(matrix, [0, 1]).all():
        raise ValueError("context must contain only binary values 0 and 1")

    return matrix.astype(bool, copy=False)


def build_hasse_diagram(
    concepts: Sequence[FormalConcept],
    context: object,
    max_seconds: float | None = 90.0,
) -> HasseDiagram:
    """Build the exact cover relation for a complete formal concept set.

    For a concept `(A, B)`, the closure of `B union {m}` is computed for
    every attribute `m` not in `B`. Its minimal strict closed supersets are
    exactly the immediate subconcepts. Edges point from upper to lower nodes.

    The supplied concepts must be the complete output of
    `enumerate_formal_concepts` for the same context. Incomplete or
    inconsistent collections are rejected.
    """
    if max_seconds is not None and (
        isinstance(max_seconds, bool)
        or not isinstance(max_seconds, Real)
        or not isfinite(float(max_seconds))
        or max_seconds <= 0
    ):
        raise ValueError("max_seconds must be a finite positive number or None")

    started_at = monotonic()

    def check_time_limit(concepts_processed: int) -> None:
        if max_seconds is not None and monotonic() - started_at > max_seconds:
            raise HasseDiagramBuildLimitError(
                float(max_seconds), concepts_processed
            )

    matrix = _validate_context(context)
    n_objects, n_attributes = matrix.shape
    n_concepts = len(concepts)

    if n_concepts == 0:
        raise ValueError("concepts must contain at least one formal concept")

    all_objects = (1 << n_objects) - 1
    all_attributes = (1 << n_attributes) - 1

    column_extents = []
    for attribute_index in range(n_attributes):
        extent_bits = 0
        for object_index in np.flatnonzero(matrix[:, attribute_index]):
            extent_bits |= 1 << int(object_index)
        column_extents.append(extent_bits)

    object_intents = []
    for object_index in range(n_objects):
        intent_bits = 0
        for attribute_index in np.flatnonzero(matrix[object_index]):
            intent_bits |= 1 << int(attribute_index)
        object_intents.append(intent_bits)

    def common_attributes(extent_bits: int) -> int:
        common = all_attributes
        remaining = extent_bits

        # The intersection over an empty extent is the full attribute set.
        while remaining:
            least_significant_bit = remaining & -remaining
            object_index = least_significant_bit.bit_length() - 1
            common &= object_intents[object_index]
            remaining ^= least_significant_bit
            if common == 0:
                break

        return common

    def extent_of_intent(intent_bits: int) -> int:
        extent_bits = all_objects
        remaining = intent_bits

        while remaining:
            least_significant_bit = remaining & -remaining
            attribute_index = least_significant_bit.bit_length() - 1
            extent_bits &= column_extents[attribute_index]
            remaining ^= least_significant_bit
            if extent_bits == 0:
                break

        return extent_bits

    intent_to_id: dict[int, int] = {}

    for concept_id, concept in enumerate(concepts):
        if not isinstance(concept, FormalConcept):
            raise TypeError("concepts must contain FormalConcept instances")

        extent_bits = concept.extent_bits
        intent_bits = concept.intent_bits

        if (
            not isinstance(extent_bits, int)
            or isinstance(extent_bits, bool)
            or extent_bits < 0
            or extent_bits & ~all_objects
        ):
            raise ValueError(f"Invalid extent bitset for concept {concept_id}")
        if (
            not isinstance(intent_bits, int)
            or isinstance(intent_bits, bool)
            or intent_bits < 0
            or intent_bits & ~all_attributes
        ):
            raise ValueError(f"Invalid intent bitset for concept {concept_id}")
        if concept.extent_size != extent_bits.bit_count():
            raise ValueError(f"Incorrect extent_size for concept {concept_id}")
        if concept.intent_size != intent_bits.bit_count():
            raise ValueError(f"Incorrect intent_size for concept {concept_id}")
        if intent_bits in intent_to_id:
            raise ValueError("concept collection contains duplicate intents")

        if extent_of_intent(intent_bits) != extent_bits:
            raise ValueError(f"Concept {concept_id} has an inconsistent extent")
        if common_attributes(extent_bits) != intent_bits:
            raise ValueError(f"Concept {concept_id} has an inconsistent intent")

        intent_to_id[intent_bits] = concept_id

    top_ids = [
        concept_id
        for concept_id, concept in enumerate(concepts)
        if concept.extent_bits == all_objects
    ]
    bottom_ids = [
        concept_id
        for concept_id, concept in enumerate(concepts)
        if concept.intent_bits == all_attributes
    ]
    if len(top_ids) != 1 or len(bottom_ids) != 1:
        raise ValueError(
            "concept collection is incomplete: expected exactly one top and bottom"
        )

    edges = []

    for upper_id, upper in enumerate(concepts):
        check_time_limit(upper_id)
        candidates: dict[int, int] = {}

        for attribute_index, attribute_extent in enumerate(column_extents):
            if attribute_index % 8 == 0:
                check_time_limit(upper_id)

            attribute_bit = 1 << attribute_index
            if upper.intent_bits & attribute_bit:
                continue

            child_extent = upper.extent_bits & attribute_extent
            child_intent = common_attributes(child_extent)
            lower_id = intent_to_id.get(child_intent)

            if lower_id is None:
                raise ValueError(
                    "concept collection is incomplete or belongs to another context"
                )
            if lower_id != upper_id:
                candidates[lower_id] = child_intent

        # A candidate is a cover only when no other candidate has an intent
        # strictly between the upper and this candidate's intent.
        ordered_candidates = sorted(
            candidates.items(),
            key=lambda item: (item[1].bit_count(), item[0]),
        )
        minimal_candidates: list[tuple[int, int]] = []

        for lower_id, lower_intent in ordered_candidates:
            has_intermediate = any(
                (selected_intent & lower_intent) == selected_intent
                for _, selected_intent in minimal_candidates
            )
            if not has_intermediate:
                minimal_candidates.append((lower_id, lower_intent))

        edges.extend(
            (upper_id, lower_id)
            for lower_id, _ in minimal_candidates
        )

    unique_edges = tuple(sorted(set(edges)))
    lower_neighbors = [[] for _ in range(n_concepts)]
    upper_neighbors = [[] for _ in range(n_concepts)]
    for upper_id, lower_id in unique_edges:
        lower_neighbors[upper_id].append(lower_id)
        upper_neighbors[lower_id].append(upper_id)

    def reachable(start: int, adjacency: list[list[int]]) -> set[int]:
        reached = {start}
        stack = [start]
        while stack:
            node = stack.pop()
            for neighbor in adjacency[node]:
                if neighbor not in reached:
                    reached.add(neighbor)
                    stack.append(neighbor)
        return reached

    if len(reachable(top_ids[0], lower_neighbors)) != n_concepts:
        raise ValueError("concept collection is incomplete or disconnected")
    if len(reachable(bottom_ids[0], upper_neighbors)) != n_concepts:
        raise ValueError("concept collection is incomplete or disconnected")

    return HasseDiagram(
        n_concepts=n_concepts,
        edges=unique_edges,
    )

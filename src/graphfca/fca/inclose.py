"""Exact formal-concept enumeration with the In-Close2 algorithm.

The binary context is stored as an object-by-attribute matrix. Extents and
intents use Python integer bitsets for compact intersections and subset tests.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from numbers import Real
from time import monotonic

import numpy as np


@dataclass(frozen=True, slots=True)
class FormalConcept:
    """A formal concept represented by object and attribute bitsets."""

    extent_bits: int
    intent_bits: int
    extent_size: int
    intent_size: int


class ConceptEnumerationLimitError(RuntimeError):
    """Raised when enumeration reaches a configured safety limit."""

    def __init__(self, limit_name: str, limit_value: int | float, concepts_found: int):
        self.limit_name = limit_name
        self.limit_value = limit_value
        self.concepts_found = concepts_found
        super().__init__(
            f"{limit_name} limit ({limit_value}) reached after {concepts_found} concepts"
        )


def bitset_indices(bitset: int):
    """Yield the indices of set bits in ascending order."""
    if not isinstance(bitset, int) or bitset < 0:
        raise ValueError("bitset must be a non-negative integer")

    remaining = bitset
    while remaining:
        least_significant_bit = remaining & -remaining
        yield least_significant_bit.bit_length() - 1
        remaining ^= least_significant_bit


def _validate_context(context: object) -> np.ndarray:
    matrix = np.asarray(context)

    if matrix.ndim != 2:
        raise ValueError("context must be a two-dimensional matrix")
    if matrix.shape[0] == 0:
        raise ValueError("context must contain at least one object")
    if matrix.shape[1] == 0:
        raise ValueError("context must contain at least one attribute")
    if not np.isin(matrix, [0, 1]).all():
        raise ValueError("context must contain only binary values 0 and 1")

    return matrix.astype(bool, copy=False)


def enumerate_formal_concepts(
    context: object,
    max_concepts: int | None = 250_000,
    max_seconds: float | None = 90.0,
) -> list[FormalConcept]:
    """Enumerate every formal concept using In-Close2.

    A pandas DataFrame or a NumPy array can be passed. If a safety limit is
    reached, an exception is raised instead of returning an incomplete list.

    Set max_concepts or max_seconds to None to disable the respective limit.
    """
    if max_concepts is not None:
        if (
            not isinstance(max_concepts, int)
            or isinstance(max_concepts, bool)
            or max_concepts < 1
        ):
            raise ValueError("max_concepts must be a positive integer or None")

    if max_seconds is not None:
        if (
            isinstance(max_seconds, bool)
            or not isinstance(max_seconds, Real)
            or not isfinite(float(max_seconds))
            or max_seconds <= 0
        ):
            raise ValueError("max_seconds must be a finite positive number or None")

    matrix = _validate_context(context)
    n_objects, n_attributes = matrix.shape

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

    all_objects = (1 << n_objects) - 1
    all_attributes = (1 << n_attributes) - 1
    concepts = []
    started_at = monotonic()

    def check_time_limit() -> None:
        if max_seconds is not None and monotonic() - started_at > max_seconds:
            raise ConceptEnumerationLimitError(
                "time", float(max_seconds), len(concepts)
            )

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

    def visit(extent_bits: int, intent_bits: int, start_attribute: int) -> None:
        check_time_limit()
        children = []

        for attribute_index in range(start_attribute, n_attributes):
            if attribute_index % 8 == 0:
                check_time_limit()

            attribute_bit = 1 << attribute_index
            if intent_bits & attribute_bit:
                continue

            child_extent = extent_bits & column_extents[attribute_index]

            if child_extent == extent_bits:
                intent_bits |= attribute_bit
                continue

            prefix_mask = (1 << attribute_index) - 1
            child_prefix = common_attributes(child_extent) & prefix_mask
            parent_prefix = intent_bits & prefix_mask

            # Partial-closure canonicity test from In-Close2.
            if child_prefix == parent_prefix:
                children.append((child_extent, attribute_index))

        if max_concepts is not None and len(concepts) >= max_concepts:
            raise ConceptEnumerationLimitError(
                "concept", max_concepts, len(concepts)
            )

        concepts.append(
            FormalConcept(
                extent_bits=extent_bits,
                intent_bits=intent_bits,
                extent_size=extent_bits.bit_count(),
                intent_size=intent_bits.bit_count(),
            )
        )

        for child_extent, attribute_index in children:
            visit(
                child_extent,
                intent_bits | (1 << attribute_index),
                attribute_index + 1,
            )

    visit(all_objects, 0, 0)
    return concepts

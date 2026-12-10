"""Formal concept analysis algorithms."""

from .inclose import (
    ConceptEnumerationLimitError,
    FormalConcept,
    bitset_indices,
    enumerate_formal_concepts,
)

__all__ = [
    "ConceptEnumerationLimitError",
    "FormalConcept",
    "bitset_indices",
    "enumerate_formal_concepts",
]

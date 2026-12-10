"""Formal concept analysis algorithms."""

from .hasse import HasseDiagram, HasseDiagramBuildLimitError, build_hasse_diagram
from .inclose import (
    ConceptEnumerationLimitError,
    FormalConcept,
    bitset_indices,
    enumerate_formal_concepts,
)

__all__ = [
    "ConceptEnumerationLimitError",
    "FormalConcept",
    "HasseDiagram",
    "HasseDiagramBuildLimitError",
    "bitset_indices",
    "build_hasse_diagram",
    "enumerate_formal_concepts",
]

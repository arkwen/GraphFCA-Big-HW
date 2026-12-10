# FCA libraries

## Choice

The project uses two libraries from the software list in the assignment:

- Caspailleur for mining concepts and the immediate subconcept relation in binary contexts.
- FCApy for drawing line diagrams of small lattices and selected Hasse fragments.

Paspailleur is not used in the current pipeline. It focuses on pattern structures and complex non-binary descriptions, while the project converts the data into a binary formal context before FCA.

## Caspailleur

Caspailleur accepts a pandas DataFrame with binary values. Its `mine_concepts` function returns concept extents, intents, supports and order information.

For Hasse edges, use `previous_concepts`. In Caspailleur this field stores the immediate subconcepts of each concept. The `sub_concepts` field stores all subconcepts in the transitive closure and must not be treated as a list of Hasse edges.

The notebook compares Caspailleur's concept set and immediate subconcept relation with the independent In-Close2 and Hasse implementations. Concept pairs are matched by their extent and intent, not by library-specific row identifiers.

Caspailleur also provides `delta_stability`. This measure is not the same as classical formal-concept stability. The project will keep the names distinct and treat delta-stability as a separate selection criterion.

## FCApy

FCApy provides formal-context, concept-lattice and partially ordered set classes. Its `LineVizNx` visualizer draws line diagrams using NetworkX.

A complete lattice over the heart-disease context has tens of thousands of concepts, so plotting all vertices and labels is not useful. Notebook 04 therefore contains:

1. a complete four-concept example, to illustrate the full lattice;
2. a local connected fragment from the real Hasse diagram, with support and intent labels.

The local plot is not used as a substitute for the full Hasse relation.

## Reproducibility and licensing

The project keeps its In-Close2 and Hasse code as an independent reference implementation. This makes it possible to check whether the library returns the same concepts and cover edges.

The PyPI releases used as minimum requirements are Caspailleur 0.2.2 and FCApy 0.1.4.5. Both upstream projects declare GPL-3.0. Before assigning a different licence to this repository or redistributing a combined application, check the licence compatibility and distribution conditions.

## References

- Caspailleur: https://pypi.org/project/caspailleur/
- Caspailleur source: https://github.com/smartFCA/caspailleur
- FCApy: https://pypi.org/project/fcapy/
- FCApy documentation: https://fcapy.readthedocs.io/en/latest/
- Paspailleur documentation: https://smartfca.github.io/paspailleur/

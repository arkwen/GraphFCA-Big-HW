# FCA libraries

## Lattice mining

Caspailleur is the FCA engine used by the project. It mines the complete concept set from a binary pandas DataFrame and provides the concept extents, intents, support, and order information.

The project uses these fields from the mining result:

- extent: objects belonging to a formal concept;
- intent: attributes shared by all objects in that extent;
- support: number of objects in the extent;
- delta_stability: Caspailleur's local robustness measure;
- previous_concepts: immediate subconcepts;
- next_concepts: immediate superconcepts.

Use previous_concepts for direct Hasse edges. The sub_concepts field is transitive and must not be interpreted as an edge list. Caspailleur returns concepts ordered by the selected sorting parameter, so concept IDs are library row indices and must not be assumed to be stable across different settings.

The project previously included independent In-Close2 and Hasse implementations. They were removed after Caspailleur returned the same concept sets and cover relations for all five Heart Disease contexts. The current notebooks use Caspailleur as the canonical source of lattice structure and inspect its output through concept counts, cover-edge counts, and local Hasse diagrams.

## Visualisation

FCApy is used for line-diagram visualisation. Its LineVizNx visualiser draws a POSet using NetworkX. Notebook 04 builds a local neighbourhood around a real concept and passes the direct Caspailleur relations as children_dict.

The values in FCApy's children_dict must be set-like objects such as frozenset, not tuples. The complete Heart Disease lattice has tens of thousands of nodes, so the notebook displays labelled local fragments instead of an unreadable full plot.

## Measures and interpretation

Caspailleur's delta_stability is not the same as classical formal-concept stability. The project keeps these measures distinct when comparing concept-selection strategies. Label-dependent purity is calculated only after concept mining and only from training labels. The final structural selection used for the model does not use validation or outer-test labels.

## Licensing

Caspailleur and FCApy declare GPL-3.0. Check the licence terms before redistributing a combined application or changing this repository's licence.

## References

- Caspailleur: https://github.com/smartFCA/caspailleur
- Caspailleur on PyPI: https://pypi.org/project/caspailleur/
- FCApy: https://github.com/EgorDudyrev/FCApy
- FCApy documentation: https://fcapy.readthedocs.io/en/latest/
- Paspailleur: https://smartfca.github.io/paspailleur/

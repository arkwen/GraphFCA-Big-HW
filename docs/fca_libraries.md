# FCA libraries

## Lattice mining

Caspailleur is used to mine the complete concept set from a binary pandas DataFrame. It returns concept extents, intents, support and order relations.

The project uses these fields:

- extent: objects belonging to a concept;
- intent: attributes shared by those objects;
- support: number of objects in the extent;
- delta_stability: local support-drop measure;
- previous_concepts: immediate subconcepts;
- next_concepts: immediate superconcepts.

Use previous_concepts to obtain direct Hasse edges. The sub_concepts field is transitive and must not be used as an edge list. Caspailleur orders concepts according to the selected sorting parameter. Concept IDs are row indices and may change when the mining settings change.

The repository previously contained separate In-Close2 and Hasse implementations. They were removed after their results matched the Caspailleur concept sets and cover relations for all five Heart Disease contexts. The notebooks now use Caspailleur for lattice mining and inspect its output through concept counts, edge counts and local diagrams.

## Visualisation

FCApy is used to draw line diagrams. Its LineVizNx visualiser draws a POSet using NetworkX. Notebook 04 builds a local neighbourhood around a concept and passes the direct Caspailleur relations through children_dict.

FCApy expects children_dict values to be set-like objects such as frozenset, not tuples. The full Heart Disease lattices contain tens of thousands of concepts, so the notebook plots local fragments.

## Measures and interpretation

Caspailleur's delta_stability is not the classical formal-concept stability measure. In this project it is treated as a local support-drop measure. Purity uses class labels and is calculated only from training data. The final structural selection does not use validation or outer-test labels.

## Licensing

Caspailleur and FCApy declare GPL-3.0. Check their licence terms before redistributing a combined application or changing this repository's licence.

## References

- Caspailleur: https://github.com/smartFCA/caspailleur
- Caspailleur on PyPI: https://pypi.org/project/caspailleur/
- FCApy: https://github.com/EgorDudyrev/FCApy
- FCApy documentation: https://fcapy.readthedocs.io/en/latest/
- Paspailleur: https://smartfca.github.io/paspailleur/

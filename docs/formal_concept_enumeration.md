# Formal concept enumeration

## Algorithm

The project enumerates the full set of classical formal concepts using In-Close2, a Close-by-One (CbO) variant.

The binary context is represented as an object-by-attribute matrix. Each object intent and each attribute extent is encoded as a Python integer bitset. This makes extent intersections and set inclusion checks compact.

For a current concept (A, B) and an attribute j, the algorithm forms the child extent C = A intersect j'. If C = A, the attribute is added to the current intent. Otherwise, a partial-closure canonicity test checks whether the candidate is the first occurrence of that child extent under the current attribute order. Only canonical children are explored.

The search tree produced by In-Close2 is an enumeration structure. It is not the Hasse diagram of the concept lattice. The cover relation must be built in a separate step.

## Why In-Close2

NextClosure is a useful reference algorithm, but it repeatedly computes closures of candidate intents. In-Close2 uses partial closure and inherited parent intents to avoid some repeated work. The choice is appropriate for an exact first implementation on a context with a few dozen attributes.

The implementation is checked against exhaustive enumeration on small contexts. The brute-force implementation is used only in tests and the notebook sanity check.

## Safety limits

The number of formal concepts can be exponential in the size of the context. The public function therefore accepts max_concepts and max_seconds. When either limit is reached, it raises ConceptEnumerationLimitError. It never returns a partial list as if it were a complete lattice.

The notebook stores only completed concept sets in concepts_by_context. A stopped run is marked as incomplete in the summary table.

## Concept order

For concepts C1 = (A1, B1) and C2 = (A2, B2), the subconcept order is:

    C1 <= C2 iff A1 is a subset of A2 iff B2 is a subset of B1.

The cover relation is implemented separately in [hasse_diagram.md](hasse_diagram.md). It verifies that every edge is a cover, not just an arbitrary comparable pair.

## References

1. Andrews, S. (2011). In-Close2, a High Performance Formal Concept Miner.
   https://shura.shu.ac.uk/5068/
2. Andrews et al. (2020). Some Programming Optimizations for Computing Formal Concepts.
   https://shura.shu.ac.uk/26404/1/iccs20_paper.pdf
3. Kuznetsov and Obiedkov (2001). Algorithms for the Construction of Concept Lattices and Their Diagram Graphs.
   https://publications.hse.ru/data/2013/03/05/1292995056/2001%20Algorithms%20for%20the%20Construction%20of%20..ttices%20and%20Their%20Diagram%20Graphs.pdf

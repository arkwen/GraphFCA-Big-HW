# Hasse diagram construction

## Purpose

The In-Close2 search tree is an enumeration structure. It does not represent the order relation of the concept lattice. The Hasse diagram stores only cover relations between concepts.

This project uses directed edges from a superconcept to an immediate subconcept. For concepts `C1 = (A1, B1)` and `C2 = (A2, B2)`, the order is:

    C1 <= C2 iff A1 is a subset of A2 iff B2 is a subset of B1.

An edge from `C_upper` to `C_lower` therefore has a strictly larger extent and a strictly smaller intent at its source.

## Cover construction

For a concept `(A, B)`, consider each attribute `m` that is not in `B` and compute the closure:

    D_m = (B union {m})''.

Each `D_m` is a closed intent that strictly contains `B`. The immediate subconcepts of `(A, B)` are exactly the inclusion-minimal distinct intents among these candidates.

The reason is that every immediate subconcept has at least one additional attribute `m`. Its closure `D_m` lies between `B` and that subconcept. Since there is no concept strictly between a cover pair, the closure must equal the immediate subconcept. Conversely, a candidate with another candidate strictly between it and `B` cannot be a cover.

This avoids an all-pairs comparison of concepts. The implementation uses the context's object and attribute bitsets, maps closed intents to concept identifiers, and checks at most one candidate per attribute for each concept.

## Validation

The builder checks that each supplied pair is a formal concept of the given context, that intent identifiers are unique, and that every generated closure exists in the supplied concept collection. A missing closure indicates that the collection is incomplete or belongs to another context.

The tests compare the optimized edge set with a cubic pairwise reference implementation on small contexts. The notebook also checks:

- one unique top and one unique bottom concept;
- every node is reachable from the top and can reach the bottom;
- edges point from larger extents to smaller extents;
- there are no duplicate edges or self-loops.

The time limit raises an exception rather than returning a partial diagram.

## Next step

The Hasse diagram gives the exact cover graph of the full classical lattice. It is not yet the final concept graph from the CLSAGE construction. Concept selection and the adjacency procedure from Shao et al. are separate steps and will be implemented after the lattice structure is validated.

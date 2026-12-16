# Scope of the claims

This note records the evidence underlying §9 of the manuscript. It uses the earlier project review through B.3.2. All results in the draft concern finite Boolean tensors with two outer ranks equal to three and complete uniqueness at both cuts, except where the text explicitly states an elementary fact without these hypotheses.

## What is established in the literature?

| Subject | Basis for attribution | Limit of the comparison |
| --- | --- | --- |
| Conflicting cut minima | Kschischang and Sorokine (1995), [DOI](https://doi.org/10.1109/18.476317). The attribution is explicit in Reuven and Be'ery (1998), p. 581, item 3 and reference [15]. | The general phenomenon has precedence. The pages containing the 1995 example were unavailable for verification. Its codewords, ranks, factor counts and isomorphism type remain undetermined here. |
| Trellis state bounds | Reuven and Be'ery (1998), [DOI](https://doi.org/10.1109/18.661506), [full text](https://26016000-0e88-42cb-a679-329d37e9f7b4.filesusr.com/ugd/e28abc_f0e8de8f7f01462398bb06703831867b.pdf), Sections IV–V. Theorems 4 and 7 treat a designated cut. Theorem 6 also uses several levels. | Theorem 7 supplies an upper bound via a maximum matching. Its trellis may depend on the cut. The reviewed bounds do not determine whether the specific minimum covers can be joined. |
| Boolean Tucker representations | Ceulemans and Van Mechelen (2005), [Eq. (5) and §3.2](https://doi.org/10.1007/s11336-003-1067-3), type B Tucker2-HICLAS. Miettinen (2011), [Definition 6](https://doi.org/10.1109/ICDM.2011.28). | The free-middle model and Boolean Tucker operations have established formulations. |
| Identifiability | Ceulemans and Van Mechelen (2003), [Theorem 3](https://doi.org/10.1016/S0022-2496%2803%2900002-6). DeSantis, Skau, Truong and Alexandrov (2022), [§4](https://doi.org/10.1145/3522594). | Uniqueness of a given Tucker model presupposes existence. A matrix generating family and its coefficient choices are separate issues. Both are fixed at each cut in the main theorem. |

A path from the source through cut states $i,j$ to the sink divides into three subpaths. Recording the existence of each subpath gives the three factors $U,H_y,V^{\mathsf T}$. Conversely, expand each allowed block transition into a path using fresh internal vertices. This accounts for the free widths away from the two specified cuts. Several paths may read the same word. Requiring one path per word would change the cover condition. In the extremizer, the column $A\cup B$ at either cut requires both $A$ and $B$, which intersect.

## Claims made in this draft

| Statement | Status |
| --- | --- |
| The two cuts of this 13-word code have unique, incompatible minima | Verified directly in §3. Historical identity with the 1995 example is unresolved. |
| The only obstructing pattern up to aligned relabeling is the layer with nine ones $L$ | Proved under the stated hypotheses in Sections 4–6. Potential contribution. |
| Every incompatible tensor under these hypotheses has support at least 13 | Proved in §7, counting the support before any quotient. Potential contribution. |
| At 13 the active tensor forms one orbit under independent permutations of the three modes' symbols | Proved in §7 with deletion of unused symbols alone. Potential contribution. |
| The six representative families yield 841 labeled local layers over 21 pairs | Derived by hand in §8 and checked separately in Appendix A. The count depends on the convention for representatives. |

An earlier copy of the extremizer would establish precedence for the example. It would not on its own give a universal lower bound or classify all equality cases. Conversely, absence of these conclusions in the inspected material cannot establish first discovery. The draft makes no claim that these results are the first in the literature.

See [the bibliography](../paper/references.bib) for publication details. No external article is redistributed here.

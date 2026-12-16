# Incompatible rank-three Boolean factorizations of tensor unfoldings

**Hualei Li** · Preprint candidate · version 1.0.0 · unpublished

[Read the paper](paper/main.pdf) · [Computational appendix](paper/certificate.pdf) · [Verify the data](certificate/README.md) · [Prior work](docs/literature_review.md)

Can two unique optimal rectangle covers of consecutive cuts be realized by the same transitions? Even at width three, the answer can be negative. In this setting a single uncovered entry in one layer detects the failure.

## Main result

Let $T\subseteq X\times Y\times Z$ be finite. Suppose the unfoldings with row sets $X$ and $Z$ both have Boolean rank three. At each cut assume that the entire minimum factorization is unique up to permutation of the three rectangles. Overlaps and nonmaximal rectangles are allowed.

The two outer minima are **incompatible** when there are no common Boolean endpoint matrices $U,V$ of width three and Boolean matrices $H_y$ such that $M_y=U H_y V^{\mathsf T}$ for every $y$. The middle Tucker width is unrestricted.

* For the obstruction test, delete unused symbols and identify equal outer slices. Incompatibility holds exactly when independent outer relabelings take both endpoint families to $\{A,B,C\}$ and at least one layer to $L$ under those same relabelings.
* Every incompatible tensor under these hypotheses has at least **13 ones**. Equality holds precisely for the two layers $L,E$ up to independent modewise relabelings and insertion of unused symbols. The equality statement requires **no merging** of active symbols.
* The extremizer has unfolding ranks $(3,2,3)$. Its only coordinatewise minimal feasible Tucker width triples are $(3,2,4)$ and $(4,2,3)$.

Here $A=\{1,2\}$, $B=\{1,3\}$ and $C=\{2,4\}$. The extremizer is

$$
L=\begin{pmatrix}0&1&0&1\\1&1&1&0\\0&1&0&1\\1&0&1&0\end{pmatrix},
\qquad
E=\begin{pmatrix}1&1&0&0\\1&1&0&0\\0&0&0&0\\0&0&0&0\end{pmatrix}.
$$

In $L$, the rectangles $B\times C$ and $C\times B$ cover eight ones. No legal generator rectangle reaches $(2,2)$. The second layer forces the remaining generator $A$ on both sides.

## Reading guide

| Question | Manuscript | Source |
| --- | --- | --- |
| What is quantified and what counts as unique? | §2, Theorem 2.3 | [Definitions](paper/sections/model.tex) |
| How does the example work? | §3 | [Explicit factors](paper/sections/witness.tex) |
| Why do six endpoint families suffice? | Sections 4–5 | [Reduction](paper/sections/reduction.tex) and [types](paper/sections/types.tex) |
| Why is there only one obstruction orbit? | §6, Proposition 6.2 | [Layer proof](paper/sections/layers.tex) |
| Why is the support bound sharp? | §7 | [Equality proof](paper/sections/sharp.tex) |
| Where does 841 come from? | §8, Proposition 8.1 | [Combinatorial count](paper/sections/count.tex) |
| Which statements have precedent? | §9 | [Scope and references](paper/sections/prior.tex) |
| How can the calculation be reproduced? | Appendix A | [Certificate](certificate/README.md) |

The proof in Sections 2–8 uses set arguments. [Proof notes](docs/proof_notes.md) connect Corollary 5.2 to the separate exhaustive search in Appendix A.1. Complete uniqueness fixes each cut separately. Incompatibility prevents a least feasible triple even though there are two minimal triples in the example.

The computation reduces 111 type sets to 31 orbits, 19 irredundant candidates and 6 families. Across 21 unordered pairs with repetition, 837 of 841 labeled admissible layers are coverable. The other four form one orbit with aligned families. See the [summary](certificate/results.json), [endpoint table](certificate/endpoints.csv) and [layer table](certificate/layers.csv).

The [tensor data](examples/extremal_tensor.json) use mode order $X,Y,Z$. In the [binary code](examples/extremal_tensor.txt), both outer symbols use two bits in the order 00, 01, 10, 11. The middle symbol uses one bit. The cuts follow bits 2 and 3.

## Reproduce the calculation

From the repository root, use Python 3.9 or later with its standard library. The scripts run offline. Keep assertions enabled.

```sh
python3 -m unittest discover -s tests -v
python3 certificate/verify.py
python3 certificate/enumerate_layers.py build/data
```

The last command keeps a copy in a new or empty directory. On Windows, `py -3` can replace `python3`. The verifier regenerates the archived data in a temporary directory, checks the manifest, and uses a second method to verify the endpoint search, the layers, the extremizer and the nine equality candidates. A successful run ends with `PASS`. The same checks run under `make check`.

## Build the manuscript

With GNU Make, pdfLaTeX, BibTeX and a TeX Live installation including Latin Modern, AMS packages, mathtools, microtype, booktabs, array, geometry, hyperref and bookmark, run `make paper`. Both PDFs are placed in [paper](paper/). The Makefile fixes the build epoch for reproducible timestamps. It does not set the publication date. The article and the standalone appendix share [one appendix source](paper/sections/certificate.tex).

For a manual build, run the commands below. The two outputs will be in the `paper` directory.

```sh
cd paper
pdflatex -halt-on-error main.tex
bibtex main
pdflatex -halt-on-error main.tex
pdflatex -halt-on-error main.tex
pdflatex -halt-on-error certificate.tex
pdflatex -halt-on-error certificate.tex
```

## Research status

Conflict between cut minima has a documented precedent in trellis theory. The conditional classification, sharp bound and equality proof are the results submitted here for scrutiny. Priority for these claims and for the specific example remains open in this draft. See the [evidence and limitations](docs/literature_review.md).

Please cite Hualei Li, *Incompatible rank-three Boolean factorizations of tensor unfoldings*, unpublished preprint, version 1.0.0. Machine-readable metadata are in [CITATION.cff](CITATION.cff). No license has been selected. No DOI has been assigned. This candidate has no claim of peer review. Run `sha256sum -c SHA256SUMS` on the unmodified checkout to verify the release files.

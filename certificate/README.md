# Computational certificate

This directory accompanies [Appendix A](../paper/certificate.pdf). The analytic proof in the [paper](../paper/main.pdf) supplies the reduction from arbitrary finite alphabets. The certificate checks the remaining finite objects and the explicit example.

## Run from the repository root

```sh
python3 certificate/verify.py
python3 -m unittest discover -s tests -v
```

Use Python 3.9 or later, with assertions enabled. No packages or network calls are needed. On Windows, use `py -3` in place of `python3`. To keep a fresh copy of the tables choose a new or empty directory.

```sh
python3 certificate/enumerate_layers.py build/data
```

The generator refuses to write into a nonempty directory. The verification command creates its own temporary directory. It verifies both manifests and compares all files byte for byte. The archive is UTF-8 with LF line endings. The manifest checks internal consistency. The mathematical checks also rerun without trusting the archived counts.

## Two computations

1. [enumerate_layers.py](enumerate_layers.py) identifies type sets under all six generator orders. After the three elementary redundancy tests, it searches all triples of nonempty distinct subsets for alternative generators of the uniquely represented profiles. An embedded list of 13 older alternatives is checked **after** each search. It has no role in candidate generation or pruning. The generator then fills layers one bit at a time, pruning prefixes that have no allowed completion, and evaluates every one of the 512 cores per pair. It checks the extremizer by a direct rectangle search branching on an uncovered one, evaluates the two Tucker realizations, and scans all 1,820 weight-four second layers.
2. [verify.py](verify.py) also constructs every Cartesian product of allowed rows and checks its columns. It finds the union of the legal rectangles directly, then tests the uncovered entries and the simultaneous relabelings. For each small unfolding under study it takes nonempty subsets of the ones. A subset is a rectangle iff its size is the product of its two projection sizes. It tries unordered combinations up to size three, including nonmaximal rectangles. The nine candidates in the equality proof are constructed directly as products of two generator sets. The two solvers share the mathematical conventions and input example. They use different layer and rectangle algorithms.

The verifier reconstructs the orbits with integer bit masks. For each of the 19 candidates it explicitly forms all eight unions for every triple of different nonempty subsets, checking the entire target list, the number of solutions and both sets of alternative witnesses. These tests run on fresh output before the first read of the archived tables. The proof in Sections 4–5 of the paper provides an independent combinatorial classification. The bounded rectangle solver is intended only for these small instances.

## Conventions

Mode order is $X,Y,Z$. Matrix entries are binary digits, rows separated by `/` in CSV files. The two example layers are `M0` and `M1` in code and $L,E$ in the paper. Bit strings have significant leading zeros. Use a CSV parser that keeps fields as strings. A support such as `13` denotes points 1 and 3. A dash denotes the empty support. All displayed positions start at one.

For an ordered list of generators, the membership words `100`, `010`, `110`, `001`, `101`, `011`, `111` have type digits 1 through 7 in that order. The canonical string is the least sorted type list over all six permutations of the generators. Each digit is one point. Generator letters in the proof assign names by structural role.

| Family | Canonical string | Class | Ordered generators in the table | Point order in the table |
| --- | --- | --- | --- | --- |
| P1 | 1256 | I | B, C, A | B, C, AB, AC |
| P2 | 1356 | II | A, B, C | A, AB, AC, BC |
| P3 | 12356 | I | B, C, A | B, C, BC, AB, AC |
| P4 | 12567 | I | B, C, A | B, C, AB, AC, ABC |
| P5 | 13567 | II | A, B, C | A, AB, AC, BC, ABC |
| P6 | 123567 | I | B, C, A | B, C, BC, AB, AC, ABC |

For P1, the new order `3412` selects old points 3, 4, 1, 2, giving the paper's point order AB, AC, B, C. The order `4321` also interchanges B and C. The generator columns in [the example](../examples/extremal_tensor.json) use the order A, B, C.

## Archived files

| File | Contents |
| --- | --- |
| [endpoints.csv](expected/endpoints.csv) | 31 orbits. `orbit` counts labeled type sets. `columns` and `unique_profiles` record point supports. `all_triples` counts generating families on the 19 survivors of the redundancy tests. `new_alternative` is a computed witness. `original_alternative` and `original_valid` record the earlier witness and its check. |
| [pairs.csv](expected/pairs.csv) | 21 unordered pairs with repetition. `left` and `right` are family numbers. For each pair, `local = good + bad`. |
| [layers.csv](expected/layers.csv) | 841 labeled admissible matrices. `left` and `right` are type strings. `weight` counts ones. `core_count` counts preimages under the fixed factors. `core` lists a core row by row or is empty for an obstruction. |
| [obstructions.json](expected/obstructions.json) | Four exceptions. `allowed_core` marks all legal rectangles. `uncovered` gives the missed entry. `orders_to_standard` gives old row and column indices in the new order, simultaneously aligning the layer and both families. |
| [basic.json](expected/basic.json) | All minimum covers for the three unfoldings in mode order. Each rectangle is a pair of indicator strings. The entries `324` and `423` give full Tucker factors and a core indexed by outer, middle, outer indices. `core_count` uses common rank-three endpoints and layer order $L,E$. |
| [equality.csv](expected/equality.csv) | Nine locally admissible weight-four second layers, with numbers of complete minimum covers of the two outer unfoldings. Only $E$ gives two unique covers. |
| [results.json](expected/results.json) | Computed counts, survivor codes, rank and cover multiplicities, and equality checks. |
| [summary.txt](expected/summary.txt) | Counts and exit checks from the enumeration. |
| [SHA256SUMS.txt](expected/SHA256SUMS.txt) | SHA-256 digests of the eight data files above. |

The copies of endpoints.csv, layers.csv and results.json in this directory are convenience exports. The verifier compares all three with fresh output as well as checking the full archive.

The 841 entries count a zero matrix once per pair. They use one fixed orientation per pair and retain labeled layers. The four uncovered cases form one orbit preserving the endpoint families. The code uses `P1-P1-040` and analogous identifiers, with numbering local to each pair.

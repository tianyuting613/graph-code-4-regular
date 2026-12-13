# Verification files for *Optimal connectivity codes in non-bipartite regular graphs of every degree at least four*

[Read the paper (PDF, 13 pages)](Optimal_connectivity_graph_codes_in_all_degrees_at_least_four.pdf)

The programs below reproduce the finite computations in the paper by Bo Ning and Yuting Tian.
They use Python 3.10 or later and only the standard library. All checks are deterministic
and use exact arithmetic.

## Reproduce Appendix A

Run [the Appendix A program](verify_appendix_A.py) from the repository directory.
It combines the two code blocks in the paper and needs no input files.

```console
python verify_appendix_A.py
```

The [recorded output](verify_appendix_A_output.txt) is

```text
Verified: 20160 vertices, 21504 edges, cycle (37, 9), P^5 = I.
```

- A breadth-first search from the identity reaches all 20,160 vertices of the selected
  subgraph $H_0(e_1)$ and counts 21,504 edges.
- The program follows the edge types printed in the paper and checks that they form
  a simple cycle of length 37 with 9 edges of type 1.
- For $P = S_2 S_3 S_2 S_3 S_4$, the program checks the entries of $P$ and verifies
  $P^5 = I$. Repeating the word `23234` five times gives a closed walk of length 25
  and voltage zero. The paper uses this walk to prove that the cyclic lifts are non-bipartite.

## Independent checks of the degree-four construction

The paper uses symmetry to reduce the connectivity and cycle checks for all 15 nonzero
vectors to the case $u=e_1$. Two additional programs check the construction independently.

```console
python check_seed_certificate.py seed_certificate.json
python verify_seed_no_assert.py
```

| Program | What it checks | Recorded output |
| --- | --- | --- |
| [`check_seed_certificate.py`](check_seed_certificate.py) | Validates the [certificate](seed_certificate.json) for $H_0(e_1)$, including a spanning tree with 20,159 edges and a cycle with an odd number of type 1 edges. | [Certificate check](check_seed_certificate_output.txt) |
| [`verify_seed_no_assert.py`](verify_seed_no_assert.py) | Checks directly that each of the 15 selected subgraphs is connected, has 21,504 edges and contains a cycle with an odd number of type 1 edges. | [All 15 subgraphs](verify_seed_no_assert_output.txt) |

The paper proves the cyclic lift and degree-raising constructions for the infinite families.
These steps require no further computation.

## Version cited in the paper

The [revision cited in the paper](https://github.com/tianyuting613/graph-code-4-regular/tree/ed2b2edbf967a262329c7d6a00d9d92bf25056a6)
preserves the two independent programs, the certificate and both recorded outputs.
Those five files are unchanged here. The current version also includes the standalone
Appendix A program and its output.

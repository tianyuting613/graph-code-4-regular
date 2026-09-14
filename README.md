# Verification files for *Optimal connectivity graph-codes in all degrees at least four*

This repository contains the finite certificate and the two independent Python
checks used for the computer-assisted seed lemma in the paper
*Optimal connectivity graph-codes in all degrees at least four*.

## Files

| File | Purpose |
| --- | --- |
| `seed_certificate.json` | Spanning-tree and odd-cycle certificate for the representative selected subgraph |
| `check_seed_certificate.py` | Independent certificate checker |
| `check_seed_certificate_output.txt` | Recorded output of the certificate checker |
| `verify_seed_no_assert.py` | Direct verification of all fifteen nonzero functionals |
| `verify_seed_no_assert_output.txt` | Recorded output of the direct verification |

Both programs use only the Python standard library. They use explicit
conditional checks that raise exceptions, rather than proof-critical Python
`assert` statements. No randomness is used.

## Reproduce the checks

With Python 3.10 or later, run:

```console
python check_seed_certificate.py seed_certificate.json
python verify_seed_no_assert.py
```

The certificate checker should report:

```text
certificate accepted
representative u = 1
vertices = 20160
selected_edges = 21504
spanning_tree_edges = 20159
odd_S1_cycle_length = 37
```

The direct verifier reports the result for every nonzero functional
`u = 1, ..., 15`, followed by a summary confirming that all fifteen selected
subgraphs are connected and contain an odd `S1`-voltage cycle.

## Scope of the computation

The computation verifies only the finite seed assertion. The infinite family
of cyclic voltage lifts and the dimension-raising construction are proved in
the paper.

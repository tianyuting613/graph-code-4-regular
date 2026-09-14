#!/usr/bin/env python3
"""Deterministic no-assert verifier for the 4-regular seed graph.

Usage:
    python3 verify_seed_no_assert.py

This verifier checks all fifteen selected graphs (H_0)_u directly.  It uses only
the Python standard library and explicit RuntimeError checks.
"""
from __future__ import annotations

from itertools import product
from collections import deque


def check(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def mat_mul(A: tuple[int, ...], B: tuple[int, ...]) -> tuple[int, ...]:
    out = []
    for ar in A:
        row = 0
        for j in range(4):
            if (ar >> j) & 1:
                row ^= B[j]
        out.append(row)
    return tuple(out)


def mat_vec(A: tuple[int, ...], v: int) -> int:
    res = 0
    for i, row in enumerate(A):
        if (row & v).bit_count() & 1:
            res |= 1 << i
    return res


def dot(u: int, v: int) -> int:
    return (u & v).bit_count() & 1


def rank_rows(rows: tuple[int, ...] | list[int]) -> int:
    rows = list(rows)
    r = 0
    for bit in range(4):
        pivot = None
        for k in range(r, len(rows)):
            if (rows[k] >> bit) & 1:
                pivot = k
                break
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for k in range(len(rows)):
            if k != r and ((rows[k] >> bit) & 1):
                rows[k] ^= rows[r]
        r += 1
    return r


def rows_from(M: list[list[int]]) -> tuple[int, ...]:
    return tuple(sum(M[i][j] << j for j in range(4)) for i in range(4))


I = (1, 2, 4, 8)
S = [
    rows_from([[1, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 1], [0, 0, 0, 1]]),
    rows_from([[1, 0, 0, 1], [1, 1, 1, 1], [0, 0, 1, 1], [0, 0, 0, 1]]),
    rows_from([[0, 1, 0, 0], [1, 0, 0, 0], [0, 1, 1, 1], [1, 1, 0, 1]]),
    rows_from([[1, 0, 1, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 1, 1, 1]]),
]

for i, Si in enumerate(S):
    check(mat_mul(Si, Si) == I, f"S_{i+1} is not an involution")
    check(mat_vec(Si, 1 << i) == (1 << i), f"S_{i+1} does not fix e_{i+1}")
check(len(set(S)) == 4, "the four matrices are not distinct")
check(all(Si != I for Si in S), "one of the matrices is the identity")
print("matrix checks passed")

GL = []
for rows in product(range(16), repeat=4):
    if rank_rows(rows) == 4:
        GL.append(tuple(rows))
check(len(GL) == 20160, f"expected |GL(4,2)| = 20160, found {len(GL)}")
idx = {A: i for i, A in enumerate(GL)}
print("|GL(4,2)| =", len(GL))


def selected_subgraph_data(u: int) -> tuple[bool, int, bool]:
    n = len(GL)
    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    edges: set[tuple[int, int]] = set()
    for A in GL:
        a = idx[A]
        for i, Si in enumerate(S):
            lab = mat_vec(A, 1 << i)
            if dot(u, lab):
                B = mat_mul(A, Si)
                b = idx[B]
                x, y = (a, b) if a < b else (b, a)
                if (x, y) not in edges:
                    edges.add((x, y))
                    voltage = 1 if i == 0 else 0
                    adj[x].append((y, voltage))
                    adj[y].append((x, voltage))

    seen = [False] * n
    q = deque([0])
    seen[0] = True
    while q:
        v = q.popleft()
        for w, _ in adj[v]:
            if not seen[w]:
                seen[w] = True
                q.append(w)
    connected = all(seen)

    potential: list[int | None] = [None] * n
    potential[0] = 0
    q = deque([0])
    odd_voltage_cycle = False
    while q:
        v = q.popleft()
        for w, voltage in adj[v]:
            required = potential[v] ^ voltage
            if potential[w] is None:
                potential[w] = required
                q.append(w)
            elif potential[w] != required:
                odd_voltage_cycle = True
    check(connected == all(p is not None for p in potential), "connectivity/potential traversal mismatch")
    return connected, len(edges), odd_voltage_cycle


for u in range(1, 16):
    connected, edge_count, odd_cycle = selected_subgraph_data(u)
    print(f"u={u:02d}: connected={connected}, edges={edge_count}, odd_S1_cycle={odd_cycle}")
    check(connected, f"selected graph for u={u} is disconnected")
    check(edge_count == 21504, f"selected graph for u={u} has {edge_count} edges, expected 21504")
    check(odd_cycle, f"selected graph for u={u} has no odd S1-voltage cycle")

print("verified: all 15 selected subgraphs are connected, have 21504 edges, and contain an odd S1-voltage cycle")

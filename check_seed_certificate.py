#!/usr/bin/env python3
"""Small checker for the q71 seed certificate.

Usage:
    python3 check_seed_certificate.py seed_certificate.json

The checker uses only the Python standard library.  It reconstructs the seed graph
from the four matrices in the paper, checks a spanning-tree parent array for the
representative selected graph (H_0)_u with u=1, and checks an odd S_1-voltage
simple cycle.  It uses explicit exceptions rather than assert statements.
"""
from __future__ import annotations

from itertools import product
from collections import deque
import json
import sys


def fail(message: str) -> None:
    raise RuntimeError(message)


def check(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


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


def build_gl() -> tuple[list[tuple[int, ...]], dict[tuple[int, ...], int]]:
    for i, Si in enumerate(S):
        check(mat_mul(Si, Si) == I, f"S_{i+1} is not an involution")
        check(mat_vec(Si, 1 << i) == (1 << i), f"S_{i+1} does not fix e_{i+1}")
    check(len(set(S)) == 4, "the four matrices S_i are not distinct")
    check(all(Si != I for Si in S), "one matrix S_i is the identity")

    GL = []
    for rows in product(range(16), repeat=4):
        if rank_rows(rows) == 4:
            GL.append(tuple(rows))
    check(len(GL) == 20160, f"expected |GL(4,2)|=20160, found {len(GL)}")
    return GL, {A: i for i, A in enumerate(GL)}


def selected_edge_info(a: int, b: int, u: int, GL: list[tuple[int, ...]], idx: dict[tuple[int, ...], int]) -> tuple[int, int] | None:
    """Return (generator_index, S1_voltage) if {a,b} is a selected seed edge."""
    A = GL[a]
    B = GL[b]
    for i, Si in enumerate(S):
        if mat_mul(A, Si) == B:
            lab = mat_vec(A, 1 << i)
            if dot(u, lab):
                return i, 1 if i == 0 else 0
            return None
        if mat_mul(B, Si) == A:
            lab = mat_vec(B, 1 << i)
            if dot(u, lab):
                return i, 1 if i == 0 else 0
            return None
    return None


def count_selected_edges(u: int, GL: list[tuple[int, ...]], idx: dict[tuple[int, ...], int]) -> int:
    edges = set()
    for a, A in enumerate(GL):
        for i, Si in enumerate(S):
            lab = mat_vec(A, 1 << i)
            if dot(u, lab):
                b = idx[mat_mul(A, Si)]
                x, y = (a, b) if a < b else (b, a)
                edges.add((x, y))
    return len(edges)


def check_certificate(path: str) -> None:
    with open(path, "r", encoding="utf-8") as f:
        cert = json.load(f)

    GL, idx = build_gl()
    n = len(GL)
    u = cert.get("representative_u")
    check(cert.get("format") == "q71_seed_certificate_v1", "unrecognized certificate format")
    check(u == 1, f"expected representative_u=1, found {u!r}")
    check(cert.get("vertex_count") == n, "wrong vertex_count in certificate")

    selected_edge_count = count_selected_edges(u, GL, idx)
    check(selected_edge_count == 21504, f"expected 21504 selected edges, found {selected_edge_count}")
    check(cert.get("selected_edge_count") == selected_edge_count, "wrong selected_edge_count in certificate")

    parent = cert.get("parent")
    check(isinstance(parent, list), "parent array is missing or not a list")
    check(len(parent) == n, f"parent array has length {len(parent)}, expected {n}")
    root = cert.get("root")
    check(root == 0, f"expected root 0, found {root!r}")
    check(parent[root] == -1, "root parent must be -1")

    children = [[] for _ in range(n)]
    for v, p in enumerate(parent):
        check(isinstance(p, int), f"parent[{v}] is not an integer")
        if v == root:
            continue
        check(0 <= p < n, f"parent[{v}]={p} is out of range")
        info = selected_edge_info(v, p, u, GL, idx)
        check(info is not None, f"parent edge {v}-{p} is not a legal selected edge")
        children[p].append(v)

    seen = [False] * n
    q = deque([root])
    seen[root] = True
    while q:
        v = q.popleft()
        for w in children[v]:
            check(not seen[w], f"parent array contains a repeated child visit at vertex {w}")
            seen[w] = True
            q.append(w)
    check(all(seen), "the parent array does not reach every vertex")

    cycle = cert.get("odd_cycle")
    check(isinstance(cycle, list), "odd_cycle is missing or not a list")
    check(len(cycle) >= 4, "odd_cycle is too short")
    check(cycle[0] == cycle[-1], "odd_cycle must repeat its first vertex at the end")
    internal = cycle[:-1]
    check(len(set(internal)) == len(internal), "odd_cycle is not simple")

    parity = 0
    for j, (a, b) in enumerate(zip(cycle, cycle[1:])):
        check(isinstance(a, int) and isinstance(b, int), f"cycle edge {j} has a non-integer endpoint")
        check(0 <= a < n and 0 <= b < n, f"cycle edge {j} has an endpoint out of range")
        info = selected_edge_info(a, b, u, GL, idx)
        check(info is not None, f"cycle edge {a}-{b} is not a legal selected edge")
        parity ^= info[1]
    check(parity == 1, "the certified cycle has even S_1-voltage")

    print("certificate accepted")
    print("representative u = 1")
    print(f"vertices = {n}")
    print(f"selected_edges = {selected_edge_count}")
    print(f"spanning_tree_edges = {n - 1}")
    print(f"odd_S1_cycle_length = {len(cycle) - 1}")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python3 check_seed_certificate.py seed_certificate.json", file=sys.stderr)
        return 2
    try:
        check_certificate(argv[1])
    except Exception as exc:
        print(f"certificate rejected: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

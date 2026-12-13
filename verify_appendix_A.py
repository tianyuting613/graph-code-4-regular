from collections import deque


def matrix(*rows):
    # Each row is a four-bit integer, with column 1 at the left.
    return tuple(int(row, 2) for row in rows)


COLUMN_MASKS = (8, 4, 2, 1)
I = matrix("1000", "0100", "0010", "0001")
S = (
    matrix("1001", "0100", "0011", "0001"),
    matrix("1001", "1111", "0011", "0001"),
    matrix("0100", "1000", "0111", "1101"),
    matrix("1010", "0100", "0010", "0111"),
)


def multiply(left, right):
    product = []
    for row in left:
        result = 0
        for mask, right_row in zip(COLUMN_MASKS, right):
            if row & mask:
                result ^= right_row
        product.append(result)
    return tuple(product)


seen, queue = {I}, deque([I])
degree_sum = 0
while queue:
    A = queue.popleft()
    for mask, generator in zip(COLUMN_MASKS, S):
        if A[0] & mask:
            degree_sum += 1
            B = multiply(A, generator)
            if B not in seen:
                seen.add(B)
                queue.append(B)
if len(seen) != 20160 or degree_sum != 2 * 21504:
    raise RuntimeError("Incorrect vertex or edge count")

start = matrix("1111", "0110", "1011", "1100")
word = "1413243134231324313423414132431342314"
if start not in seen or len(word) != 37 or word.count("1") != 9:
    raise RuntimeError("Incorrect cycle starting matrix, length, or parity")
A = start
visited = set()
for edge_type in word:
    i = int(edge_type) - 1
    if A in visited or not (A[0] & COLUMN_MASKS[i]):
        raise RuntimeError("Repeated vertex or unselected edge in cycle")
    visited.add(A)
    A = multiply(A, S[i])
if A != start:
    raise RuntimeError("Cycle does not close")

P = I
for edge_type in "23234":
    P = multiply(P, S[int(edge_type) - 1])
if P != matrix("0100", "1110", "0101", "0010"):
    raise RuntimeError("Incorrect product P")
power = I
for _ in range(5):
    power = multiply(power, P)
if power != I:
    raise RuntimeError("P^5 is not the identity")

print("Verified: 20160 vertices, 21504 edges, cycle (37, 9), P^5 = I.")

from typing import List

def solution(n: int, conflictingPairs: List[List[int]]) -> int:
    m = len(conflictingPairs)
    starts = [[] for _ in range(n + 2)]
    for idx, pair in enumerate(conflictingPairs):
        a, b = pair
        i, j = (a, b) if a < b else (b, a)
        starts[i].append((j, idx))
    g = [n + 1] * (n + 2)
    h = [n + 1] * (n + 2)
    unique = [-1] * (n + 2)
    min1 = n + 1
    min2 = n + 1
    count1 = 0
    min_pair = -1
    for l in range(n, 0, -1):
        for j, idx in starts[l]:
            if j < min1:
                min2 = min1
                min1 = j
                count1 = 1
                min_pair = idx
            elif j == min1:
                count1 += 1
                min_pair = -1
            elif j < min2:
                min2 = j
        g[l] = min1
        h[l] = min2
        unique[l] = min_pair if count1 == 1 else -1
    total = 0
    delta = [0] * m
    for l in range(1, n + 1):
        old = g[l] - l if g[l] > l else 0
        total += old
        u = unique[l]
        if u != -1:
            new = h[l] - l if h[l] > l else 0
            delta[u] += new - old
    return total + max(delta) if delta else total

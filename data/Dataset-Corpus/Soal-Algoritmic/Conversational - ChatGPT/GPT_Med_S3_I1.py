from typing import List

def minConnectedGroups(intervals: List[List[int]], k: int) -> int:
    intervals.sort()

    merged = []
    for s, e in intervals:
        if not merged or s > merged[-1][1]:
            merged.append([s, e])
        else:
            if e > merged[-1][1]:
                merged[-1][1] = e

    m = len(merged)
    if m == 1:
        return 1

    starts = [x[0] for x in merged]
    ends = [x[1] for x in merged]

    best = 0
    r = 0
    for l in range(m):
        if r < l:
            r = l
        while r + 1 < m and starts[r + 1] - ends[l] <= k:
            r += 1
        best = max(best, r - l)

    return m - best
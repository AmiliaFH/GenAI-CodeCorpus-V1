from typing import List

def solution(intervals: List[List[int]], k: int) -> int:
    if not intervals:
        return 1

    intervals.sort(key=lambda x: (x[0], x[1]))

    groups = []
    start, end = intervals[0][0], intervals[0][1]

    for s, e in intervals[1:]:
        if s <= end:
            end = max(end, e)
        else:
            groups.append([start, end])
            start, end = s, e

    groups.append([start, end])

    m = len(groups)
    left = 0
    best = 1

    for right in range(m):
        while left < right and groups[right][0] - groups[left][1] > k:
            left += 1
        if groups[right][0] - groups[left][1] <= k:
            best = max(best, right - left + 1)

    return m - best + 1
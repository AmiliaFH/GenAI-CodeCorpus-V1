def minConnectedGroups(intervals, k):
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

    left = 0
    best = 1

    for right in range(m):
        while left < right and merged[right][0] - merged[left][1] > k:
            left += 1
        if right - left + 1 > best:
            best = right - left + 1

    return m - best + 1
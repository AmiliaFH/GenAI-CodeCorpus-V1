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

    j = 0
    best = 1
    for i in range(m):
        if j < i:
            j = i
        while j + 1 < m and merged[j + 1][0] - merged[i][1] <= k:
            j += 1
        if j - i + 1 > best:
            best = j - i + 1

    return m - best + 1
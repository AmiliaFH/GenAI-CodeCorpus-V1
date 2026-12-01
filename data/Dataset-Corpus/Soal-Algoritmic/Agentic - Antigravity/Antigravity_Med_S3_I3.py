def minConnectedGroups(intervals, k):
    if not intervals:
        return 0

    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    merged = []
    for s, e in sorted_intervals:
        if merged and s <= merged[-1][1]:
            if e > merged[-1][1]:
                merged[-1][1] = e
        else:
            merged.append([s, e])

    m = len(merged)
    if m <= 1:
        return m

    starts = [g[0] for g in merged]
    ends = [g[1] for g in merged]

    best = 0
    i = 0
    for j in range(m):
        while starts[j] - ends[i] > k:
            i += 1
        span = j - i
        if span > best:
            best = span

    return m - best

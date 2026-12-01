def main(intervals, k):
    if not intervals:
        return 0

    intervals.sort()
    merged = []
    for start, end in intervals:
        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)

    m = len(merged)
    if m <= 1:
        return m

    left = 0
    best = 1

    for right in range(m):
        while left <= right and merged[right][0] - merged[left][1] > k:
            left += 1
        best = max(best, right - left + 1)

    return m - (best - 1)
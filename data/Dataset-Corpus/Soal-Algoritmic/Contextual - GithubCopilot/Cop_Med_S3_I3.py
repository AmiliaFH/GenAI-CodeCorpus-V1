def solution(intervals, k):
    if not intervals:
        return 0

    intervals.sort()
    groups = []
    for start, end in intervals:
        if not groups or start > groups[-1][1]:
            groups.append([start, end])
        else:
            groups[-1][1] = max(groups[-1][1], end)

    n = len(groups)
    if n <= 1:
        return n

    left = 0
    best = 1

    for right in range(n):
        while left < right and groups[right][0] - groups[left][1] > k:
            left += 1
        best = max(best, right - left + 1)

    return n - best + 1
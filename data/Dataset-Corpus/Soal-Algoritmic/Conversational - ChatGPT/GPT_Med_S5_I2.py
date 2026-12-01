def maxFreeTime(eventTime, k, startTime, endTime):
    n = len(startTime)

    gaps = [0] * (n + 1)
    gaps[0] = startTime[0]
    for i in range(1, n):
        gaps[i] = startTime[i] - endTime[i - 1]
    gaps[n] = eventTime - endTime[-1]

    prefix = [0]
    for g in gaps:
        prefix.append(prefix[-1] + g)

    ans = 0
    limit = min(k, n)
    for m in range(limit + 1):
        for l in range(n - m + 1):
            r = l + m - 1
            total = prefix[l + m + 1] - prefix[l]
            if total > ans:
                ans = total
    return ans
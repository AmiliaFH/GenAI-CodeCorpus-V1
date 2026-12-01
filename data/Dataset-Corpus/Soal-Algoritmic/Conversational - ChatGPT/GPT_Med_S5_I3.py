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
    limit = min(k + 1, n)
    for l in range(limit + 1):
        r = l + k
        if r > n:
            break
        ans = max(ans, prefix[r + 1] - prefix[l])

    return ans
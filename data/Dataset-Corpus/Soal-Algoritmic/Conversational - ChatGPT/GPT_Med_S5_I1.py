def maxFreeTime(eventTime, k, startTime, endTime):
    n = len(startTime)

    gaps = [0] * (n + 1)
    gaps[0] = startTime[0]
    for i in range(1, n):
        gaps[i] = startTime[i] - endTime[i - 1]
    gaps[n] = eventTime - endTime[-1]

    prefix = [0] * (n + 2)
    for i in range(n + 1):
        prefix[i + 1] = prefix[i] + gaps[i]

    durations = [endTime[i] - startTime[i] for i in range(n)]

    window_duration = 0
    ans = 0
    for l in range(n + 1):
        r = min(n - 1, l + k - 1)
        if l == 0:
            window_duration = sum(durations[:k]) if k <= n else sum(durations)
        elif r < n:
            window_duration += durations[r] - durations[l - 1]
        else:
            window_duration -= durations[l - 1]

        right_gap = min(n, l + k)
        free_time = prefix[right_gap + 1] - prefix[l] + window_duration
        if free_time > ans:
            ans = free_time

    return ans
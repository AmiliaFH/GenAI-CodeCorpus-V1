def maxFreeTime(eventTime: int, k: int, startTime: list[int], endTime: list[int]) -> int:
    n = len(startTime)
    gaps = [0] * (n + 1)
    prev_end = 0
    for i in range(n):
        gaps[i] = startTime[i] - prev_end
        prev_end = endTime[i]
    gaps[n] = eventTime - prev_end

    window_size = min(k + 1, n + 1)
    current_sum = sum(gaps[:window_size])
    max_free = current_sum

    for i in range(window_size, n + 1):
        current_sum += gaps[i] - gaps[i - window_size]
        if current_sum > max_free:
            max_free = current_sum

    return max_free

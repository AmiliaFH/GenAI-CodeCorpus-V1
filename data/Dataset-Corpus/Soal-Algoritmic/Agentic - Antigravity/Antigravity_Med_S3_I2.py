def min_connected_groups(intervals: list[list[int]], k: int) -> int:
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
    if m == 1:
        return 1

    gaps = [merged[i + 1][0] - merged[i][1] for i in range(m - 1)]

    left = 0
    curr_sum = 0
    max_window = 0

    for right in range(len(gaps)):
        curr_sum += gaps[right]
        while curr_sum > k:
            curr_sum -= gaps[left]
            left += 1
        window_len = right - left + 1
        if window_len > max_window:
            max_window = window_len

    return m - max_window

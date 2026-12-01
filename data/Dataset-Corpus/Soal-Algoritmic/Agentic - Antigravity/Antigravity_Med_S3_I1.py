def min_groups_after_adding_interval(intervals, k):
    intervals = sorted(intervals, key=lambda x: x[0])

    groups = []
    cur_start, cur_end = intervals[0]
    for s, e in intervals[1:]:
        if s <= cur_end:
            cur_end = max(cur_end, e)
        else:
            groups.append((cur_start, cur_end))
            cur_start, cur_end = s, e
    groups.append((cur_start, cur_end))

    n = len(groups)
    if n == 1:
        return 1

    gaps = [groups[i + 1][0] - groups[i][1] for i in range(n - 1)]

    max_bridged = 0
    left = 0
    window_sum = 0
    for right in range(len(gaps)):
        window_sum += gaps[right]
        while window_sum > k:
            window_sum -= gaps[left]
            left += 1
        max_bridged = max(max_bridged, right - left + 1)

    return n - max_bridged


if __name__ == "__main__":
    print(min_groups_after_adding_interval([[1, 3], [5, 6], [8, 10]], 3))  # 2
    print(min_groups_after_adding_interval([[5, 10], [1, 1], [3, 3]], 1))  # 3

def maxSubarrays(n, conflictingPairs):
    by_right = [[] for _ in range(n + 1)]

    for idx, (a, b) in enumerate(conflictingPairs):
        if a > b:
            a, b = b, a
        by_right[b].append((a, idx))

    gain = [0] * len(conflictingPairs)

    max1 = 0
    max2 = 0
    max1_count = 0
    max1_id = -1

    base = 0

    for right in range(1, n + 1):
        for left, idx in by_right[right]:
            if left > max1:
                max2 = max1
                max1 = left
                max1_count = 1
                max1_id = idx
            elif left == max1:
                max1_count += 1
                max1_id = -1
            elif left > max2:
                max2 = left

        base += right - max1

        if max1_count == 1:
            gain[max1_id] += max1 - max2

    return base + max(gain)
def solution(n: int, conflictingPairs: list[list[int]]) -> int:
    buckets = [[] for _ in range(n + 2)]
    for idx, pair in enumerate(conflictingPairs):
        a, b = pair
        low, high = (a, b) if a < b else (b, a)
        buckets[low].append((high, idx))

    min1 = n + 1
    min2 = n + 1
    unique_idx = -1
    min1_count = 0
    total = 0
    benefit = [0] * len(conflictingPairs)

    for left in range(n, 0, -1):
        for right, idx in buckets[left]:
            if right < min1:
                min2 = min1
                min1 = right
                min1_count = 1
                unique_idx = idx
            elif right == min1:
                min1_count += 1
                unique_idx = -1
            elif right < min2:
                min2 = right

        if min1_count != 1:
            unique_idx = -1

        max_seg = max(min1 - left, 0)
        next_seg = max((min2 if min1_count == 1 else min1) - left, 0)
        total += max_seg

        if unique_idx != -1:
            benefit[unique_idx] += next_seg - max_seg

    return total + max(benefit)

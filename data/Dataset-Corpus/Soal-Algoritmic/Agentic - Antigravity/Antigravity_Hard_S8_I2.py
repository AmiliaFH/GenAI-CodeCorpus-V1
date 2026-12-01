import bisect
from typing import List


def gcd_values_at_index(nums: List[int], queries: List[int]) -> List[int]:
    max_v = max(nums)

    freq = [0] * (max_v + 1)
    for x in nums:
        freq[x] += 1

    pair_count_multiple = [0] * (max_v + 1)
    for d in range(1, max_v + 1):
        total = 0
        for m in range(d, max_v + 1, d):
            total += freq[m]
        pair_count_multiple[d] = total * (total - 1) // 2

    exact = [0] * (max_v + 1)
    for d in range(max_v, 0, -1):
        total = pair_count_multiple[d]
        for m in range(2 * d, max_v + 1, d):
            total -= exact[m]
        exact[d] = total

    values = []
    prefix = []
    cumulative = 0
    for d in range(1, max_v + 1):
        if exact[d] > 0:
            cumulative += exact[d]
            values.append(d)
            prefix.append(cumulative)

    answer = []
    for q in queries:
        idx = bisect.bisect_right(prefix, q)
        answer.append(values[idx])
    return answer


if __name__ == "__main__":
    print(gcd_values_at_index([2, 3, 4], [0, 2, 2]))
    print(gcd_values_at_index([4, 4, 2, 1], [5, 3, 1, 0]))
    print(gcd_values_at_index([2, 2], [0, 0]))

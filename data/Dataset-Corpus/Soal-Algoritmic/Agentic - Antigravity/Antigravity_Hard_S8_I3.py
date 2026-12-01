from bisect import bisect_left
from itertools import accumulate
from typing import List


def gcdValues(nums: List[int], queries: List[int]) -> List[int]:
    max_val = max(nums)
    freq = [0] * (max_val + 1)
    for x in nums:
        freq[x] += 1

    cnt_multiple = [0] * (max_val + 1)
    for d in range(1, max_val + 1):
        total = 0
        for m in range(d, max_val + 1, d):
            total += freq[m]
        cnt_multiple[d] = total

    at_least = [0] * (max_val + 1)
    for d in range(1, max_val + 1):
        c = cnt_multiple[d]
        at_least[d] = c * (c - 1) // 2

    exact = at_least[:]
    for d in range(max_val, 0, -1):
        for m in range(2 * d, max_val + 1, d):
            exact[d] -= exact[m]

    divisors = []
    counts = []
    for d in range(1, max_val + 1):
        if exact[d] > 0:
            divisors.append(d)
            counts.append(exact[d])

    prefix = list(accumulate(counts))

    answer = []
    for q in queries:
        idx = bisect_left(prefix, q + 1)
        answer.append(divisors[idx])

    return answer

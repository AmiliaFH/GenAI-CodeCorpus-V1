from bisect import bisect_right
from itertools import accumulate
from typing import List


def solve(nums: List[int], queries: List[int]) -> List[int]:
    max_v = max(nums)

    cnt = [0] * (max_v + 1)
    for v in nums:
        cnt[v] += 1

    multiples = [0] * (max_v + 1)
    for d in range(1, max_v + 1):
        total = 0
        for m in range(d, max_v + 1, d):
            total += cnt[m]
        multiples[d] = total

    exact = [0] * (max_v + 1)
    for d in range(max_v, 0, -1):
        m = multiples[d]
        pairs = m * (m - 1) // 2
        k = 2 * d
        while k <= max_v:
            pairs -= exact[k]
            k += d
        exact[d] = pairs

    divisors = []
    prefix = []
    running = 0
    for d in range(1, max_v + 1):
        if exact[d] > 0:
            divisors.append(d)
            running += exact[d]
            prefix.append(running)

    answer = []
    for q in queries:
        idx = bisect_right(prefix, q)
        answer.append(divisors[idx])

    return answer

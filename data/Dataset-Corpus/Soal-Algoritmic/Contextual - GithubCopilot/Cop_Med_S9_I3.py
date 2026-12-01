from collections import deque
from typing import List

def function(nums: List[int], k: int, m: int) -> int:
    n = len(nums)
    prefix = [0] * (n + 1)
    for i, v in enumerate(nums):
        prefix[i + 1] = prefix[i] + v

    neg_inf = -10**18
    prev = [neg_inf] * (n + 1)
    prev[0] = 0

    for _ in range(k):
        curr = [neg_inf] * (n + 1)
        dq = deque()

        for i in range(1, n + 1):
            start = i - m
            if start >= 0:
                value = prev[start] - prefix[start]
                while dq and dq[-1][1] <= value:
                    dq.pop()
                dq.append((start, value))

            if dq:
                candidate = prefix[i] + dq[0][1]
            else:
                candidate = neg_inf

            curr[i] = max(curr[i - 1], candidate)

        prev = curr

    return prev[n]
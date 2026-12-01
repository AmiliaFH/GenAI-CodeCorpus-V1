from typing import List

def function(nums: List[int], k: int, m: int) -> int:
    n = len(nums)
    if k == 0:
        return 0

    prefix = [0] * (n + 1)
    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x

    NEG = -10**30
    dp_prev = [NEG] * (n + 1)
    dp_prev[0] = 0

    for _ in range(k):
        dp_curr = [NEG] * (n + 1)
        best = NEG
        for i in range(1, n + 1):
            if i >= m:
                candidate = dp_prev[i - m] - prefix[i - m]
                if candidate > best:
                    best = candidate
            dp_curr[i] = max(dp_curr[i - 1], prefix[i] + best)
        dp_prev = dp_curr

    return dp_prev[n]
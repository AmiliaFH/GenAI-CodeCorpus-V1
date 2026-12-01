from typing import List


def maxSumOfKSubarrays(nums: List[int], k: int, m: int) -> int:
    n = len(nums)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + nums[i]

    NEG_INF = float('-inf')
    dp_prev = [0] * (n + 1)  # dp[0][i] = 0 for all i

    for j in range(1, k + 1):
        dp_cur = [NEG_INF] * (n + 1)
        running_max = NEG_INF
        for i in range(1, n + 1):
            t = i - m
            if t >= 0:
                candidate = dp_prev[t] - prefix[t]
                if candidate > running_max:
                    running_max = candidate
            best_end_here = prefix[i] + running_max
            prev = dp_cur[i - 1]
            dp_cur[i] = best_end_here if best_end_here > prev else prev
        dp_prev = dp_cur

    return dp_prev[n]

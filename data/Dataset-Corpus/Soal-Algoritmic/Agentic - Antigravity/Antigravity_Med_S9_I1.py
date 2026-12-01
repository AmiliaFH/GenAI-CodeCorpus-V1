def maxSumOfSubarrays(nums, k, m):
    n = len(nums)
    NEG_INF = float('-inf')

    prefix = [0] * (n + 1)
    for i in range(1, n + 1):
        prefix[i] = prefix[i - 1] + nums[i - 1]

    dp_prev = [0] * (n + 1)
    dp_curr = [0] * (n + 1)
    e_curr = [NEG_INF] * (n + 1)

    for j in range(1, k + 1):
        dp_curr[0] = NEG_INF
        e_curr[0] = NEG_INF
        for i in range(1, n + 1):
            best = NEG_INF
            if e_curr[i - 1] != NEG_INF:
                best = e_curr[i - 1] + nums[i - 1]
            if i - m >= 0 and dp_prev[i - m] != NEG_INF:
                cand = dp_prev[i - m] + (prefix[i] - prefix[i - m])
                if cand > best:
                    best = cand
            e_curr[i] = best
            dp_curr[i] = max(dp_curr[i - 1], e_curr[i])
        dp_prev, dp_curr = dp_curr, dp_prev

    return dp_prev[n]


if __name__ == "__main__":
    print(maxSumOfSubarrays([1, 2, -1, 3, 3, 4], 2, 2))  # 13
    print(maxSumOfSubarrays([-10, 3, -1, -2], 4, 1))      # -10

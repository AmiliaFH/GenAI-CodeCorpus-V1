def solution(nums, k, m):
    n = len(nums)
    prefix = [0] * (n + 1)
    for i, val in enumerate(nums, 1):
        prefix[i] = prefix[i - 1] + val

    dp_prev = [0] * (n + 1)
    NEG_INF = -10**18

    for _ in range(k):
        dp_curr = [NEG_INF] * (n + 1)
        best = NEG_INF

        for i in range(1, n + 1):
            if i >= m:
                start = i - m
                candidate = dp_prev[start] - prefix[start]
                if candidate > best:
                    best = candidate

            dp_curr[i] = max(dp_curr[i - 1], best + prefix[i])

        dp_prev = dp_curr

    return dp_prev[n]
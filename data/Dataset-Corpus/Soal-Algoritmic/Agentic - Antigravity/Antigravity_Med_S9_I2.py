def maxSumOfKSubarrays(nums, k, m):
    n = len(nums)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + nums[i]

    NEG_INF = float('-inf')
    dp_prev = [0] * (n + 1)  # dp for 0 subarrays selected

    for j in range(1, k + 1):
        dp_cur = [NEG_INF] * (n + 1)
        running_max = NEG_INF
        for i in range(n + 1):
            t = i - m
            if t >= 0:
                candidate = dp_prev[t] - prefix[t]
                if candidate > running_max:
                    running_max = candidate
            if i > 0:
                dp_cur[i] = dp_cur[i - 1]
            if running_max != NEG_INF:
                val = running_max + prefix[i]
                if val > dp_cur[i]:
                    dp_cur[i] = val
        dp_prev = dp_cur

    return dp_prev[n]

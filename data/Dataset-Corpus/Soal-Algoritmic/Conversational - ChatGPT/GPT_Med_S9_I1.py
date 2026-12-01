def maxSum(nums, k, m):
    n = len(nums)
    neg_inf = float("-inf")

    prefix = [0] * (n + 1)
    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x

    prev = [neg_inf] * (n + 1)
    prev[0] = 0

    for _ in range(k):
        cur = [neg_inf] * (n + 1)
        best = neg_inf

        for i in range(1, n + 1):
            if i >= m:
                start = i - m
                best = max(best, prev[start] - prefix[start])

            if best != neg_inf:
                cur[i] = max(cur[i - 1], prefix[i] + best)

        prev = cur

    return prev[n]
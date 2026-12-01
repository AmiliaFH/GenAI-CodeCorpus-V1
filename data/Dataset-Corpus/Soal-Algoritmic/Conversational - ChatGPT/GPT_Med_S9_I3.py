def main(nums, k, m):
    n = len(nums)
    prefix = [0] * (n + 1)

    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x

    neg_inf = float("-inf")
    dp = [neg_inf] * (n + 1)
    dp[0] = 0

    for _ in range(k):
        new_dp = [neg_inf] * (n + 1)
        best = neg_inf

        for i in range(1, n + 1):
            if i - m >= 0:
                best = max(best, dp[i - m] - prefix[i - m])

            if best != neg_inf:
                new_dp[i] = max(new_dp[i - 1], prefix[i] + best)

            else:
                new_dp[i] = new_dp[i - 1]

        dp = new_dp

    return dp[n]
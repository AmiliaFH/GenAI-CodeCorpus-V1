def minMaxSubsequenceSum(nums, k):
    MOD = 10**9 + 7
    nums.sort()
    n = len(nums)

    if k == 1:
        return (2 * sum(nums)) % MOD

    inv = [1] * (k + 1)
    for i in range(2, k + 1):
        inv[i] = pow(i, MOD - 2, MOD)

    def contributions(arr):
        res = 0
        dp = [0] * k
        dp[0] = 1
        for i, x in enumerate(arr):
            cnt = sum(dp)
            res = (res + x * cnt) % MOD
            upto = min(i + 1, k - 1)
            for j in range(upto, 0, -1):
                dp[j] = (dp[j] + dp[j - 1]) % MOD
        return res

    max_sum = contributions(nums)
    min_sum = contributions(nums[::-1])
    return (max_sum + min_sum) % MOD
def solve(nums, k):
    MOD = 10**9 + 7

    if not nums:
        return 0

    nums.sort()
    n = len(nums)
    max_t = min(k - 1, n - 1)

    inv = [0] * (max_t + 1)
    if max_t >= 1:
        inv[1] = 1
        for i in range(2, max_t + 1):
            inv[i] = MOD - (MOD // i) * inv[MOD % i] % MOD

    def comb_sum(m):
        if m < 0:
            return 0
        res = 1
        comb = 1
        limit = min(max_t, m)
        for t in range(1, limit + 1):
            comb = comb * (m - t + 1) % MOD * inv[t] % MOD
            res = (res + comb) % MOD
        return res

    total = 0
    for i, val in enumerate(nums):
        count = (comb_sum(i) + comb_sum(n - i - 1)) % MOD
        total = (total + (val % MOD) * count) % MOD

    return total
def solution(nums, k):
    MOD = 10**9 + 7
    nums.sort()
    n = len(nums)

    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % MOD

    inv_fact = [1] * (n + 1)
    inv_fact[n] = pow(fact[n], MOD - 2, MOD)
    for i in range(n, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % MOD

    def comb(a, b):
        if b < 0 or b > a:
            return 0
        return fact[a] * inv_fact[b] % MOD * inv_fact[a - b] % MOD

    ans = 0

    for i, x in enumerate(nums):
        cnt = 1
        limit = min(k - 1, n - i - 1)
        for t in range(1, limit + 1):
            cnt = (cnt + comb(n - i - 1, t)) % MOD
        ans = (ans + x * cnt) % MOD

    for i, x in enumerate(nums):
        cnt = 1
        limit = min(k - 1, i)
        for t in range(1, limit + 1):
            cnt = (cnt + comb(i, t)) % MOD
        ans = (ans + x * cnt) % MOD

    return ans % MOD
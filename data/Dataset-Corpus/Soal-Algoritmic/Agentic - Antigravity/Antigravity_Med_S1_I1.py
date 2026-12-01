def min_max_subsequence_sum(nums: list[int], k: int) -> int:
    MOD = 10**9 + 7
    n = len(nums)
    a = sorted(nums)

    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % MOD

    inv_fact = [1] * (n + 1)
    inv_fact[n] = pow(fact[n], MOD - 2, MOD)
    for i in range(n, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % MOD

    def comb(nn: int, rr: int) -> int:
        if rr < 0 or rr > nn:
            return 0
        return fact[nn] * inv_fact[rr] % MOD * inv_fact[nn - rr] % MOD

    # f[x] = sum_{j=0}^{min(k-1, x)} C(x, j)  -> count of ways x can act as
    # a "side" pool when picking up to (k-1) more elements from it.
    f = [0] * n
    for x in range(n):
        upper = min(k - 1, x)
        s = 0
        for j in range(upper + 1):
            s = (s + comb(x, j)) % MOD
        f[x] = s

    ans = 0
    for i in range(n):
        ans = (ans + a[i] * (f[i] + f[n - 1 - i])) % MOD

    return ans


if __name__ == "__main__":
    print(min_max_subsequence_sum([1, 2, 3], 2))  # 24
    print(min_max_subsequence_sum([5, 0, 6], 1))   # 22
    print(min_max_subsequence_sum([1, 1, 1], 2))   # 12

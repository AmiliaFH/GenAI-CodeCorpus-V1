def solve(nums, k):
    MOD = 10**9 + 7
    nums.sort()
    n = len(nums)

    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % MOD

    invfact = [1] * (n + 1)
    invfact[n] = pow(fact[n], MOD - 2, MOD)
    for i in range(n, 0, -1):
        invfact[i - 1] = invfact[i] * i % MOD

    def comb(a, b):
        if b < 0 or b > a:
            return 0
        return fact[a] * invfact[b] % MOD * invfact[a - b] % MOD

    def calc_counts():
        cnt = [0] * n
        s = 0
        for i in range(n):
            if i == 0:
                s = 1
            else:
                add = 0
                up = min(k - 1, i)
                for t in range(up + 1):
                    add += comb(i, t)
                    if add >= MOD:
                        add -= MOD
                s = add
            cnt[i] = s
        return cnt

    cnt = calc_counts()

    ans = 0
    for i, v in enumerate(nums):
        ans = (ans + v * cnt[i]) % MOD
        ans = (ans + v * cnt[n - 1 - i]) % MOD

    return ans
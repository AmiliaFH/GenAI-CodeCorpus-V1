def main(nums, k):
    MOD = 10**9 + 7
    n = len(nums)
    if n == 0 or k <= 0:
        return 0

    k = min(k, n)
    arr = sorted(nums)

    groups = []
    i = 0
    while i < n:
        j = i
        while j < n and arr[j] == arr[i]:
            j += 1
        groups.append((arr[i], j - i))
        i = j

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

    sum_min = [0] * (k + 1)
    sum_max = [0] * (k + 1)

    greater = 0
    for value, count in reversed(groups):
        ge = greater + count
        limit = min(k, ge)
        for s in range(1, limit + 1):
            cnt = (comb(ge, s) - comb(greater, s)) % MOD
            sum_min[s] = (sum_min[s] + value * cnt) % MOD
        greater = ge

    smaller = 0
    for value, count in groups:
        le = smaller + count
        limit = min(k, le)
        for s in range(1, limit + 1):
            cnt = (comb(le, s) - comb(smaller, s)) % MOD
            sum_max[s] = (sum_max[s] + value * cnt) % MOD
        smaller = le

    ans = 0
    for s in range(1, k + 1):
        ans = (ans + sum_min[s] + sum_max[s]) % MOD

    return ans
def maxMinSubsequenceSum(nums, k):
    MOD = 10**9 + 7
    n = len(nums)
    nums = sorted(nums)

    # Precompute factorials and inverse factorials up to n
    max_n = n + 1
    fact = [1] * (max_n)
    for i in range(1, max_n):
        fact[i] = fact[i - 1] * i % MOD
    inv_fact = [1] * max_n
    inv_fact[max_n - 1] = pow(fact[max_n - 1], MOD - 2, MOD)
    for i in range(max_n - 2, -1, -1):
        inv_fact[i] = inv_fact[i + 1] * (i + 1) % MOD

    def comb(a, b):
        if b < 0 or b > a:
            return 0
        return fact[a] * inv_fact[b] % MOD * inv_fact[a - b] % MOD

    def prefix_comb_sum(a, limit):
        # sum_{j=0}^{limit} C(a, j) mod MOD
        m = min(limit, a)
        s = 0
        for j in range(m + 1):
            s = (s + comb(a, j)) % MOD
        return s

    total = 0
    for i in range(n):
        # count of subsequences where nums[i] is the max:
        # choose 0..k-1 elements from the i elements smaller than/equal-index before it
        max_count = prefix_comb_sum(i, k - 1)
        # count of subsequences where nums[i] is the min:
        # choose 0..k-1 elements from the (n-1-i) elements after it
        min_count = prefix_comb_sum(n - 1 - i, k - 1)

        total = (total + nums[i] * (max_count + min_count)) % MOD

    return total % MOD


if __name__ == "__main__":
    print(maxMinSubsequenceSum([1, 2, 3], 2))  # 24
    print(maxMinSubsequenceSum([5, 0, 6], 1))  # 22
    print(maxMinSubsequenceSum([1, 1, 1], 2))  # 12

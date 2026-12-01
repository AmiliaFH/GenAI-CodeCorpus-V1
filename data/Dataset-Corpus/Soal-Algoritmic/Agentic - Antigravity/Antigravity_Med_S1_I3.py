def sum_of_max_min_subsequences(nums, k):
    MOD = 10**9 + 7
    n = len(nums)
    nums = sorted(nums)
    kk = min(k, n)

    # S[m] = sum_{j=0}^{kk-1} C(m, j) % MOD, for m in [0, n-1]
    # (number of ways to pick 0..kk-1 elements out of m elements)
    S = [0] * n
    row = [0] * kk
    row[0] = 1
    S[0] = 1

    for m in range(1, n):
        limit = min(m, kk - 1)
        for j in range(limit, 0, -1):
            row[j] = (row[j] + row[j - 1]) % MOD
        S[m] = sum(row[:limit + 1]) % MOD

    ans = 0
    for i in range(n):
        # nums[i] as max -> choose 0..kk-1 elements from the i smaller elements
        s_max = S[i]
        # nums[i] as min -> choose 0..kk-1 elements from the (n-1-i) larger elements
        s_min = S[n - 1 - i]
        ans = (ans + nums[i] * ((s_max + s_min) % MOD)) % MOD

    return ans % MOD


if __name__ == "__main__":
    print(sum_of_max_min_subsequences([1, 2, 3], 2))   # 24
    print(sum_of_max_min_subsequences([5, 0, 6], 1))   # 22
    print(sum_of_max_min_subsequences([1, 1, 1], 2))   # 12

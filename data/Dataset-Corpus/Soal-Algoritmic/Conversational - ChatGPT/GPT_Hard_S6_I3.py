def sumOfGoodSubsequences(nums):
    MOD = 10**9 + 7
    MAXV = 100002

    count = [0] * MAXV
    total = [0] * MAXV

    ans = 0

    for x in nums:
        c = 1
        s = x

        if x > 0:
            c += count[x - 1]
            s += total[x - 1] + count[x - 1] * x

        if x + 1 < MAXV:
            c += count[x + 1]
            s += total[x + 1] + count[x + 1] * x

        c %= MOD
        s %= MOD

        count[x] = (count[x] + c) % MOD
        total[x] = (total[x] + s) % MOD
        ans = (ans + s) % MOD

    return ans
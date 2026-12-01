def sumOfGoodSubsequences(nums):
    MOD = 10**9 + 7
    max_val = 100001

    count = [0] * (max_val + 2)
    total = [0] * (max_val + 2)

    for x in nums:
        add_count = 1
        add_sum = x

        if x > 0:
            add_count += count[x - 1]
            add_sum += total[x - 1] + count[x - 1] * x

        if x + 1 <= max_val:
            add_count += count[x + 1]
            add_sum += total[x + 1] + count[x + 1] * x

        count[x] = (count[x] + add_count) % MOD
        total[x] = (total[x] + add_sum) % MOD

    return sum(total) % MOD
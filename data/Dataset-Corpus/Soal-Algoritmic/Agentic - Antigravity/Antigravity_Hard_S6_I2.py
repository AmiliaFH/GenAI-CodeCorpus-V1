from typing import List


def sumOfGoodSubsequences(nums: List[int]) -> int:
    MOD = 10**9 + 7
    max_val = 100001

    cnt = [0] * (max_val + 2)
    total = [0] * (max_val + 2)

    for x in nums:
        new_cnt = 1
        new_sum = x

        if x - 1 >= 0:
            new_cnt = (new_cnt + cnt[x - 1]) % MOD
            new_sum = (new_sum + total[x - 1] + x * cnt[x - 1]) % MOD

        if x + 1 <= max_val:
            new_cnt = (new_cnt + cnt[x + 1]) % MOD
            new_sum = (new_sum + total[x + 1] + x * cnt[x + 1]) % MOD

        cnt[x] = (cnt[x] + new_cnt) % MOD
        total[x] = (total[x] + new_sum) % MOD

    return sum(total) % MOD

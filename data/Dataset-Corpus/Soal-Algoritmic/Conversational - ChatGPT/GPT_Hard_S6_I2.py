def main(nums):
    MOD = 10**9 + 7
    n = max(nums) + 2

    cnt = [0] * n
    sm = [0] * n

    ans = 0

    for x in nums:
        prev_cnt = cnt[x - 1] if x > 0 else 0
        next_cnt = cnt[x + 1] if x + 1 < n else 0

        prev_sum = sm[x - 1] if x > 0 else 0
        next_sum = sm[x + 1] if x + 1 < n else 0

        new_cnt = (1 + prev_cnt + next_cnt) % MOD
        new_sum = (
            x
            + prev_sum + prev_cnt * x
            + next_sum + next_cnt * x
        ) % MOD

        cnt[x] = (cnt[x] + new_cnt) % MOD
        sm[x] = (sm[x] + new_sum) % MOD

        ans = (ans + new_sum) % MOD

    return ans
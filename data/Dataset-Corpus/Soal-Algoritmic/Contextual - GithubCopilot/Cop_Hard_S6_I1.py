def solution(nums):
    MOD = 10**9 + 7
    if not nums:
        return 0

    max_val = max(nums)
    size = max_val + 3
    count = [0] * size
    total = [0] * size

    for num in nums:
        prev_count = (count[num - 1] + count[num + 1]) % MOD
        prev_total = (total[num - 1] + total[num + 1]) % MOD

        new_count = (prev_count + 1) % MOD
        new_total = (prev_total + prev_count * num + num) % MOD

        count[num] = (count[num] + new_count) % MOD
        total[num] = (total[num] + new_total) % MOD

    return sum(total) % MOD

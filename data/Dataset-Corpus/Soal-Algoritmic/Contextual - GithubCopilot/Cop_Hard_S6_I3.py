def solution(nums):
    mod = 10**9 + 7
    if not nums:
        return 0
    max_val = max(nums)
    size = max_val + 3
    count = [0] * size
    total_sum = [0] * size
    result = 0
    for x in nums:
        prev1 = count[x - 1] if x > 0 else 0
        prev2 = count[x + 1] if x + 1 < size else 0
        sum1 = total_sum[x - 1] if x > 0 else 0
        sum2 = total_sum[x + 1] if x + 1 < size else 0
        new_count = (1 + prev1 + prev2) % mod
        new_sum = (x + sum1 + prev1 * x + sum2 + prev2 * x) % mod
        count[x] = (count[x] + new_count) % mod
        total_sum[x] = (total_sum[x] + new_sum) % mod
        result = (result + new_sum) % mod
    return result

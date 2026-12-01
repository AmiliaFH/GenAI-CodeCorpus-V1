from typing import List


def max_subarray_sum_divisible_by_k(nums: List[int], k: int) -> int:
    n = len(nums)
    INF = float('inf')
    min_prefix = [INF] * k
    min_prefix[0] = 0

    prefix = 0
    max_sum = -INF

    for i in range(1, n + 1):
        prefix += nums[i - 1]
        r = i % k

        if min_prefix[r] != INF:
            max_sum = max(max_sum, prefix - min_prefix[r])

        if prefix < min_prefix[r]:
            min_prefix[r] = prefix

    return max_sum

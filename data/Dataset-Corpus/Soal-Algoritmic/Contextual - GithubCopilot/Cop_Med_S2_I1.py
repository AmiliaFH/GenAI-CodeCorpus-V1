from typing import List

def max_sum_subarray_divisible_by_k(nums: List[int], k: int) -> int:
    prefix_sum = 0
    min_prefix = [0] * k
    seen = [False] * k
    best = -10**30

    seen[0] = True
    min_prefix[0] = 0

    for i, value in enumerate(nums, 1):
        prefix_sum += value
        rem = i % k

        if seen[rem]:
            best = max(best, prefix_sum - min_prefix[rem])
            if prefix_sum < min_prefix[rem]:
                min_prefix[rem] = prefix_sum
        else:
            seen[rem] = True
            min_prefix[rem] = prefix_sum

    return best
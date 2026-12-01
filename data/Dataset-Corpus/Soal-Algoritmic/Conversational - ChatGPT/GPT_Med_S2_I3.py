from typing import List

def maxSubarraySum(nums: List[int], k: int) -> int:
    prefix = 0
    best = -10**30
    min_prefix = [10**30] * k
    min_prefix[0] = 0

    for i, x in enumerate(nums, 1):
        prefix += x
        r = i % k
        best = max(best, prefix - min_prefix[r])
        if prefix < min_prefix[r]:
            min_prefix[r] = prefix

    return best
from typing import List

def maxSubarraySum(nums: List[int], k: int) -> int:
    INF = 10**30
    min_prefix = [INF] * k
    min_prefix[0] = 0

    prefix = 0
    ans = -INF

    for i, x in enumerate(nums, 1):
        prefix += x
        r = i % k
        if min_prefix[r] != INF:
            ans = max(ans, prefix - min_prefix[r])
        if prefix < min_prefix[r]:
            min_prefix[r] = prefix

    return ans
from typing import List

def largestAlmostMissing(nums: List[int], k: int) -> int:
    from collections import defaultdict

    count = defaultdict(int)
    n = len(nums)

    for i in range(n - k + 1):
        for x in set(nums[i:i + k]):
            count[x] += 1

    ans = -1
    for x, c in count.items():
        if c == 1:
            ans = max(ans, x)

    return ans
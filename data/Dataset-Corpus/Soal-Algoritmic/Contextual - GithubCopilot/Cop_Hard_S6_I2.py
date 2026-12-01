from typing import List
from collections import defaultdict

MOD = 10**9 + 7

def solution(nums: List[int]) -> int:
    count = defaultdict(int)
    sum_end = defaultdict(int)
    ans = 0
    for x in nums:
        c1 = count.get(x - 1, 0)
        s1 = sum_end.get(x - 1, 0)
        c2 = count.get(x + 1, 0)
        s2 = sum_end.get(x + 1, 0)

        new_count = (1 + c1 + c2) % MOD
        new_sum = (x + (s1 + c1 * x) + (s2 + c2 * x)) % MOD

        count[x] = (count[x] + new_count) % MOD
        sum_end[x] = (sum_end[x] + new_sum) % MOD
        ans = (ans + new_sum) % MOD

    return ans % MOD

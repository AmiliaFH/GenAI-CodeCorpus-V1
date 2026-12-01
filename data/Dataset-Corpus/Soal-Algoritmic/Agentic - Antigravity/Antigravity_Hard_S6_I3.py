from collections import defaultdict
from typing import List

MOD = 10**9 + 7


def sumOfGoodSubsequences(nums: List[int]) -> int:
    count = defaultdict(int)
    total = defaultdict(int)

    for x in nums:
        new_count = 1 + count[x - 1] + count[x + 1]
        new_total = x + (total[x - 1] + count[x - 1] * x) + (total[x + 1] + count[x + 1] * x)

        count[x] = (count[x] + new_count) % MOD
        total[x] = (total[x] + new_total) % MOD

    return sum(total.values()) % MOD


if __name__ == "__main__":
    print(sumOfGoodSubsequences([1, 2, 1]))
    print(sumOfGoodSubsequences([3, 4, 5]))

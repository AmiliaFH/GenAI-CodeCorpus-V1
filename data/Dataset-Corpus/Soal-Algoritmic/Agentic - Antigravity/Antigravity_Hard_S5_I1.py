from typing import List
from collections import defaultdict


class Solution:
    def maxSubarrays(self, n: int, conflictingPairs: List[List[int]]) -> int:
        groups = defaultdict(list)
        for idx, pair in enumerate(conflictingPairs):
            a, b = pair[0], pair[1]
            if a > b:
                a, b = b, a
            groups[b].append((a, idx))

        max1 = 0
        max2 = 0
        max1_idx = -1
        base_total = 0
        gain = [0] * len(conflictingPairs)

        for r in range(1, n + 1):
            if r in groups:
                for a, idx in groups[r]:
                    if a > max1:
                        max2 = max1
                        max1 = a
                        max1_idx = idx
                    elif a > max2:
                        max2 = a

            base_total += r - max1

            if max1_idx != -1:
                gain[max1_idx] += max1 - max2

        return base_total + (max(gain) if gain else 0)

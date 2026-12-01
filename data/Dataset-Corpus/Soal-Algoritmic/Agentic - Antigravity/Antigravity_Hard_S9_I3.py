from collections import Counter
from itertools import combinations
from typing import List


def numberOfPairs(nums: List[int]) -> int:
    WIDTH = 7

    def variants_within_two_swaps(s: str) -> set:
        level1 = {s}
        chars = list(s)
        n = len(s)
        for i, j in combinations(range(n), 2):
            if chars[i] != chars[j]:
                swapped = chars.copy()
                swapped[i], swapped[j] = swapped[j], swapped[i]
                level1.add(''.join(swapped))

        level2 = set(level1)
        for t in level1:
            tchars = list(t)
            for i, j in combinations(range(n), 2):
                if tchars[i] != tchars[j]:
                    swapped = tchars.copy()
                    swapped[i], swapped[j] = swapped[j], swapped[i]
                    level2.add(''.join(swapped))
        return level2

    cache = {}

    def get_reachable(s: str) -> set:
        result = cache.get(s)
        if result is None:
            result = variants_within_two_swaps(s)
            cache[s] = result
        return result

    seen_counts = Counter()
    answer = 0

    for num in nums:
        s = str(num).zfill(WIDTH)
        for variant in get_reachable(s):
            if variant in seen_counts:
                answer += seen_counts[variant]
        seen_counts[s] += 1

    return answer

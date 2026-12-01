from typing import List
from collections import Counter


def find_two_repeated_numbers(nums: List[int]) -> List[int]:
    counts = Counter(nums)
    return [num for num, cnt in counts.items() if cnt == 2]

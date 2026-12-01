from typing import List
from collections import Counter


def find_duplicates(nums: List[int]) -> List[int]:
    counts = Counter(nums)
    return [num for num, cnt in counts.items() if cnt == 2]

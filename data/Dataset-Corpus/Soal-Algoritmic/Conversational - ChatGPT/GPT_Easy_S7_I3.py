from typing import List

def minElement(nums: List[int]) -> int:
    def digit_sum(x: int) -> int:
        s = 0
        while x:
            s += x % 10
            x //= 10
        return s

    return min(digit_sum(x) for x in nums)
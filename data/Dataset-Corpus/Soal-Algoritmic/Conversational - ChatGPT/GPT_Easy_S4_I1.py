from typing import List

def countValidSelections(nums: List[int]) -> int:
    n = len(nums)

    def simulate(start: int, direction: int) -> bool:
        arr = nums[:]
        curr = start
        d = direction  # -1 = left, 1 = right

        while 0 <= curr < n:
            if arr[curr] == 0:
                curr += d
            else:
                arr[curr] -= 1
                d = -d
                curr += d

        return all(x == 0 for x in arr)

    ans = 0
    for i, v in enumerate(nums):
        if v == 0:
            if simulate(i, -1):
                ans += 1
            if simulate(i, 1):
                ans += 1
    return ans
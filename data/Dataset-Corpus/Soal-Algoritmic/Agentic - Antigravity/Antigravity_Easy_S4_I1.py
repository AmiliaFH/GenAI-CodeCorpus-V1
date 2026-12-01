from typing import List


def countValidSelections(nums: List[int]) -> int:
    n = len(nums)

    def simulate(start: int, direction: int) -> bool:
        arr = nums.copy()
        curr = start
        d = direction
        while 0 <= curr < n:
            if arr[curr] == 0:
                curr += d
            else:
                arr[curr] -= 1
                d = -d
                curr += d
        return all(x == 0 for x in arr)

    count = 0
    for i in range(n):
        if nums[i] == 0:
            if simulate(i, 1):
                count += 1
            if simulate(i, -1):
                count += 1
    return count

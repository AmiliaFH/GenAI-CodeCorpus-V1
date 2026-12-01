from typing import List

def hasIncreasingSubarrays(nums: List[int], k: int) -> bool:
    n = len(nums)
    inc = [False] * (n - k + 1)

    for start in range(n - k + 1):
        ok = True
        for i in range(start + 1, start + k):
            if nums[i] <= nums[i - 1]:
                ok = False
                break
        inc[start] = ok

    for i in range(n - 2 * k + 1):
        if inc[i] and inc[i + k]:
            return True

    return False
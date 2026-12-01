from typing import List

def hasIncreasingSubarrays(nums: List[int], k: int) -> bool:
    n = len(nums)
    inc = [False] * (n - k + 1)

    for i in range(n - k + 1):
        ok = True
        for j in range(i + 1, i + k):
            if nums[j] <= nums[j - 1]:
                ok = False
                break
        inc[i] = ok

    for i in range(n - 2 * k + 1):
        if inc[i] and inc[i + k]:
            return True

    return False
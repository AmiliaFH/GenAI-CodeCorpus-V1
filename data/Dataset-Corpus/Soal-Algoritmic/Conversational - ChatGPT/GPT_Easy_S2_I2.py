from typing import List

def getSneakyNumbers(nums: List[int]) -> List[int]:
    seen = [False] * (len(nums) - 1)
    ans = []
    for x in nums:
        if seen[x]:
            ans.append(x)
        else:
            seen[x] = True
    return ans
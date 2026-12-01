def solution(nums, k):
    n = len(nums)

    def is_strictly_increasing(start):
        for i in range(start, start + k - 1):
            if nums[i] >= nums[i + 1]:
                return False
        return True

    for start in range(n - 2 * k + 1):
        if is_strictly_increasing(start) and is_strictly_increasing(start + k):
            return True

    return False

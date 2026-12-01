def hasIncreasingSubarrays(nums, k):
    n = len(nums)

    inc = [1] * n
    for i in range(n - 2, -1, -1):
        if nums[i] < nums[i + 1]:
            inc[i] = inc[i + 1] + 1

    for i in range(n - 2 * k + 1):
        if inc[i] >= k and inc[i + k] >= k:
            return True

    return False
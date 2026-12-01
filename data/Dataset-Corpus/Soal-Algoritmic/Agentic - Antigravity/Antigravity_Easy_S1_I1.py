def find_almost_missing_integer(nums, k):
    n = len(nums)
    windows = [nums[i:i + k] for i in range(n - k + 1)]

    best = -1
    for x in set(nums):
        count = sum(1 for w in windows if x in w)
        if count == 1:
            best = max(best, x)

    return best

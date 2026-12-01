def largest_almost_missing(nums, k):
    n = len(nums)
    windows = [set(nums[i:i + k]) for i in range(n - k + 1)]
    best = -1
    for x in set(nums):
        count = sum(1 for w in windows if x in w)
        if count == 1 and x > best:
            best = x
    return best

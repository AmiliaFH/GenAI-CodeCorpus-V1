def maxSubarraySumDivisibleByK(nums, k):
    n = len(nums)
    prefix = 0
    min_prefix = [float('inf')] * k
    min_prefix[0] = 0  # prefix[0] at index 0, remainder 0

    max_sum = float('-inf')
    for i in range(1, n + 1):
        prefix += nums[i - 1]
        r = i % k
        if min_prefix[r] != float('inf'):
            max_sum = max(max_sum, prefix - min_prefix[r])
        if prefix < min_prefix[r]:
            min_prefix[r] = prefix

    return max_sum

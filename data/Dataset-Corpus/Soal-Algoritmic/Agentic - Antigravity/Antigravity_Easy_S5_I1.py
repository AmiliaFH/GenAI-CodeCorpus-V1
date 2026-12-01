def has_two_adjacent_increasing_subarrays(nums, k):
    n = len(nums)
    inc = [1] * n
    for i in range(n - 2, -1, -1):
        if nums[i] < nums[i + 1]:
            inc[i] = inc[i + 1] + 1

    for a in range(n - 2 * k + 1):
        b = a + k
        if inc[a] >= k and inc[b] >= k:
            return True
    return False

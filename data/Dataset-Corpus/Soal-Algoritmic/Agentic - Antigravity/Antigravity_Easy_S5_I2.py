def has_two_adjacent_increasing_subarrays(nums, k):
    n = len(nums)
    if n < 2 * k:
        return False

    is_inc = [False] * n
    if n > 0:
        is_inc[0] = True
    for i in range(1, n):
        is_inc[i] = nums[i] > nums[i - 1]

    run_len = [0] * n
    run_len[0] = 1
    for i in range(1, n):
        run_len[i] = run_len[i - 1] + 1 if is_inc[i] else 1

    for a in range(0, n - 2 * k + 1):
        b = a + k
        if run_len[a + k - 1] >= k and run_len[b + k - 1] >= k:
            return True

    return False


if __name__ == "__main__":
    print(has_two_adjacent_increasing_subarrays([2, 5, 7, 8, 9, 2, 3, 4, 3, 1], 3))  # True
    print(has_two_adjacent_increasing_subarrays([1, 2, 3, 4, 4, 4, 4, 5, 6, 7], 5))  # False

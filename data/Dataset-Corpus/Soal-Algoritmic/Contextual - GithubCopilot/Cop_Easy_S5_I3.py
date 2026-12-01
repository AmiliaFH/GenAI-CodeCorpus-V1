def solution(nums, k):
    n = len(nums)
    if n < 2 * k:
        return False

    inc = [False] * (n - k + 1)

    inc[0] = True
    for i in range(1, k):
        if nums[i] <= nums[i - 1]:
            inc[0] = False
            break

    for start in range(1, n - k + 1):
        inc[start] = inc[start - 1] and nums[start + k - 2] < nums[start + k - 1]

    for start in range(n - 2 * k + 1):
        if inc[start] and inc[start + k]:
            return True

    return False
def minimumSum(nums):
    def digit_sum(x):
        s = 0
        while x:
            s += x % 10
            x //= 10
        return s

    ans = float("inf")
    for num in nums:
        ans = min(ans, digit_sum(num))
    return ans
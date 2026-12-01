def minimum_digit_sum(nums):
    return min(sum(int(d) for d in str(n)) for n in nums)

def minimum_digit_sum(nums: list[int]) -> int:
    def digit_sum(n: int) -> int:
        s = 0
        while n > 0:
            s += n % 10
            n //= 10
        return s

    return min(digit_sum(num) for num in nums)

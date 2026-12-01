def main(nums):
    n = len(nums) - 2
    xor_all = 0

    for i in range(n):
        xor_all ^= i
    for num in nums:
        xor_all ^= num

    diff_bit = xor_all & -xor_all

    a = 0
    b = 0

    for i in range(n):
        if i & diff_bit:
            a ^= i
        else:
            b ^= i

    for num in nums:
        if num & diff_bit:
            a ^= num
        else:
            b ^= num

    return [a, b]
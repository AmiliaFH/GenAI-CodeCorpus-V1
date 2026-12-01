def main(nums):
    n = len(nums) - 2
    xor_all = 0

    for i in range(n):
        xor_all ^= i

    for x in nums:
        xor_all ^= x

    bit = xor_all & -xor_all

    num1 = 0
    num2 = 0

    for i in range(n):
        if i & bit:
            num1 ^= i
        else:
            num2 ^= i

    for x in nums:
        if x & bit:
            num1 ^= x
        else:
            num2 ^= x

    return [num1, num2]
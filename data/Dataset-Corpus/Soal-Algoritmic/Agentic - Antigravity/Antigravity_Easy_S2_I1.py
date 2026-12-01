def find_sneaky_numbers(nums):
    counts = [0] * (len(nums) - 2)
    result = []
    for num in nums:
        counts[num] += 1
        if counts[num] == 2:
            result.append(num)
    return result

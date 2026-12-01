def main(nums):
    n = len(nums) - 2
    if n < 2:
        return []

    counts = [0] * n
    duplicates = []

    for num in nums:
        if 0 <= num < n:
            if counts[num] == 1:
                duplicates.append(num)
            counts[num] += 1

    return duplicates

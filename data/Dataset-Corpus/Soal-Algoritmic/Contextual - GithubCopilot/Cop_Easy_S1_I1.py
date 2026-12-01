def main(nums, k):
    n = len(nums)
    if n < k:
        return -1

    freq = {}
    for i in range(n - k + 1):
        for x in nums[i:i + k]:
            freq[x] = freq.get(x, 0) + 1

    result = -1
    for x, count in freq.items():
        if count == 1:
            result = max(result, x)

    return result
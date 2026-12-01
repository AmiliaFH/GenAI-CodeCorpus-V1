def main(nums, k):
    n = len(nums)
    if n < k:
        return -1

    counts = {}
    for i in range(n - k + 1):
        window = set(nums[i:i + k])
        for x in window:
            counts[x] = counts.get(x, 0) + 1

    result = -1
    for x, c in counts.items():
        if c == 1 and x > result:
            result = x

    return result

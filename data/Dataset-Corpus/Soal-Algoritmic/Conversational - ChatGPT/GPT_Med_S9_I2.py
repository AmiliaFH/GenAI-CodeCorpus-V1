def maxSum(nums, k, m):
    n = len(nums)
    prefix = [0] * (n + 1)

    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x

    NEG = float("-inf")
    prev = [NEG] * (n + 1)
    prev[0] = 0

    for sub in range(1, k + 1):
        curr = [NEG] * (n + 1)
        best = NEG

        for i in range(1, n + 1):
            if i - m >= 0 and prev[i - m] != NEG:
                best = max(best, prev[i - m] - prefix[i - m])

            if best != NEG:
                curr[i] = prefix[i] + best

            curr[i] = max(curr[i], curr[i - 1])

        prev = curr

    return prev[n]
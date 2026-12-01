def largestAlmostMissingInteger(nums, k):
    from collections import defaultdict

    count = defaultdict(int)
    n = len(nums)

    for i in range(n - k + 1):
        seen = set()
        for j in range(i, i + k):
            seen.add(nums[j])
        for x in seen:
            count[x] += 1

    ans = -1
    for x, c in count.items():
        if c == 1:
            ans = max(ans, x)
    return ans
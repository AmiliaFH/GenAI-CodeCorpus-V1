def solution(nums, k):
    if not nums:
        return 0

    prefix_sum = 0
    best_prefix = {0: 0}
    ans = float("-inf")

    for i, value in enumerate(nums, 1):
        prefix_sum += value
        remainder = i % k

        if remainder in best_prefix:
            ans = max(ans, prefix_sum - best_prefix[remainder])

        if prefix_sum < best_prefix.get(remainder, float("inf")):
            best_prefix[remainder] = prefix_sum

    return ans